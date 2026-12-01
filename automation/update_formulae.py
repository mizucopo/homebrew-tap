"""Verify and reconcile allowlisted CLI Formulae for macOS ARM64 and Linux x86_64."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import tempfile

from automation.release_assets import (
    GitHub, MAX_UNPACKED, OWNER, SHA, STABLE, fingerprint, release_asset, release_version,
    require, version_key,
)

TARGETS = {"macos-arm64": "aarch64-apple-darwin", "linux-x86_64": "x86_64-unknown-linux-gnu"}
TOKEN = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ARCHIVE_PATH = r"[a-zA-Z0-9_.+-]+(?:/[a-zA-Z0-9_.+-]+)*"
PIN = rf'    url "[^"\n]+"\n    sha256 "{SHA}"'
PLATFORMS = re.compile(rf'^  if OS\.mac\?\n({PIN})\n  else\n({PIN})\n  end$', re.M)
COMMIT = r"[0-9a-f]{40}"


def safe_path(name):
    return (re.fullmatch(ARCHIVE_PATH, name)
            and not {".", ".."}.intersection(name.split("/")))


def load_formulae(root):
    data = json.loads((root / "automation/formulae.json").read_text())
    require(set(data) == {"formulae"} and isinstance(data["formulae"], list)
            and 0 < len(data["formulae"]) <= 100, "Invalid Formula manifest")
    tokens = set()
    for formula in data["formulae"]:
        require(set(formula) == {"token", "repository", "tag_prefix", "minimum_os", "files"},
                "Unexpected Formula manifest fields")
        token = formula["token"]
        require(re.fullmatch(TOKEN, token) and token not in tokens, "Invalid or duplicate Formula token")
        tokens.add(token)
        require(re.fullmatch(OWNER + r"/[a-z0-9][a-z0-9._-]*", formula["repository"]),
                "Source repository is outside the owner allowlist")
        require(formula["tag_prefix"] in ("", "v"), "Unsupported tag prefix")
        minimum = formula["minimum_os"]
        require(isinstance(minimum, dict) and set(minimum) == set(TARGETS)
                and all(isinstance(value, str) and value for value in minimum.values()),
                "Expected both Formula targets and their minimum OS")
        files = formula["files"]
        require(isinstance(files, list) and all(safe_path(name) for name in files),
                "Invalid Formula archive file list")
    return data["formulae"]


def asset_name(formula, version, platform):
    return f'{formula["token"]}-{version}-{platform}.tar.gz'


def archived_url(formula, version, platform):
    return (f'https://github.com/{formula["repository"]}/releases/download/'
            f'{formula["tag_prefix"]}{version}/{asset_name(formula, version, platform)}')


def formula_state(root, formula):
    path = root / "Formula" / (formula["token"] + ".rb")
    require(not path.parent.is_symlink() and not path.is_symlink(),
            "Formula path must not contain a symbolic link")
    text = path.read_text()
    blocks = list(PLATFORMS.finditer(text))
    require(len(blocks) == 1
            and len(re.findall(r'^\s*(?:url\s+"|sha256\s+|version\s+)', text, re.M)) == 4,
            "Formula needs one literal URL and SHA-256 per platform")
    block = blocks[0]
    versions, digests = set(), {}
    for platform, pin in zip(TARGETS, block.groups()):
        url, digest = re.findall(r'"([^"]+)"', pin)
        version = url.split("/")[-2] if "/" in url else ""
        version = version.removeprefix(formula["tag_prefix"])
        version_key(version)
        require(url == archived_url(formula, version, platform),
                f"Formula URL no longer matches the registered {platform} CLI archive")
        versions.add(version)
        digests[platform] = digest
    require(len(versions) == 1, "Formula platforms must pin the same version")
    return path, text, block, versions.pop(), digests


def release_files(formula, release, version):
    commit = release.get("target_commitish")
    require(isinstance(commit, str) and re.fullmatch(COMMIT, commit),
            "Release must identify its build commit")
    assets = {}
    for platform in TARGETS:
        name = asset_name(formula, version, platform)
        try:
            archive = release_asset(formula, release, name)
            checksum = release_asset(formula, release, name + ".sha256")
            require(checksum["size"] <= 256, "Oversized checksum file")
        except ValueError as error:
            raise ValueError(f"{platform}: {error}") from error
        assets[platform] = archive, checksum
    return commit, assets


class BoundedTar:
    def __init__(self, stream):
        self.stream = stream
        self.remaining = MAX_UNPACKED

    def read(self, size):
        data = self.stream.read(min(size, self.remaining + 1))
        self.remaining -= len(data)
        require(self.remaining >= 0, "Tar exceeds the uncompressed-size limit")
        return data


def binary_digest(stream, platform):
    header = stream.read(64)
    require(len(header) == 64, "Truncated executable header")
    if platform == "macos-arm64":
        magic, cpu, _, kind = struct.unpack_from("<IIII", header)
        require((magic, cpu, kind) == (0xFEEDFACF, 0x0100000C, 2),
                "Expected a thin ARM64 Mach-O executable")
    else:
        kind, cpu, version = struct.unpack_from("<HHI", header, 16)
        require(header.startswith(b"\x7fELF\x02\x01\x01") and kind in (2, 3)
                and cpu == 62 and version == 1 and struct.unpack_from("<H", header, 52)[0] == 64,
                "Expected a 64-bit ELF x86-64 executable")
    digest = hashlib.sha256(header)
    while chunk := stream.read(1024 * 1024):
        digest.update(chunk)
    return digest.hexdigest()


def validate_tar(path, formula, platform, version, commit):
    token = formula["token"]
    info, digest = None, None
    names, used_paths = {}, {}
    with gzip.open(path, "rb") as compressed:
        reader = BoundedTar(compressed)
        with tarfile.open(fileobj=reader, mode="r|") as archive:
            for member in archive:
                name = member.name
                require(len(names) < 10000 and safe_path(name)
                        and member.type in (tarfile.REGTYPE, tarfile.AREGTYPE)
                        and member.sparse is None and not member.mode & 0o7000,
                        "Unexpected or unsafe tar entry")
                require(name not in names, "Duplicate tar entry")
                names[name] = member.size
                # Homebrew also extracts these files on case-insensitive macOS volumes.
                for part in (PurePosixPath(name), *PurePosixPath(name).parents):
                    spelling = part.as_posix()
                    require(used_paths.setdefault(spelling.casefold(), spelling) == spelling,
                            "Tar paths collide on a macOS filesystem")
                if name == "BUILD-INFO.json":
                    require(0 < member.size <= 1024 * 1024, "Invalid BUILD-INFO.json size")
                    with archive.extractfile(member) as stream:
                        info = json.load(stream)
                elif name == token:
                    require(member.mode & 0o111, "Archived CLI binary is not executable")
                    with archive.extractfile(member) as stream:
                        digest = binary_digest(stream, platform)
        # Read to gzip EOF to detect truncation, CRC errors and oversized padding.
        while reader.read(1024 * 1024):
            pass

    required = {"BUILD-INFO.json", "DEPENDENCIES.txt", "LICENSE", token, *formula["files"]}
    require(all(names.get(name, 0) > 0 for name in required), "Missing required CLI archive files")
    require(not any(parent.as_posix() in names for name in names for parent in PurePosixPath(name).parents),
            "Tar files overlap a parent directory")
    expected = {"schema": 1, "version": version, "target": TARGETS[platform], "commit": commit,
                "minimum_os": formula["minimum_os"][platform], "binary_sha256": digest}
    require(isinstance(info, dict) and info.get("dirty") is False
            and all(info.get(key) == value for key, value in expected.items()),
            "CLI build metadata does not match the binary, version, target or release commit")


def download_formula(github, formula, version, commit, assets, directory):
    digests = {}
    for platform, (archive, checksum) in assets.items():
        name = asset_name(formula, version, platform)
        archive_path, checksum_path = directory / name, directory / (name + ".sha256")
        try:
            github.download(checksum, checksum_path)
            digest = github.download(archive, archive_path)
            require(checksum_path.read_bytes() == f"{digest}  {name}\n".encode(),
                    "Official checksum does not match the archive")
            validate_tar(archive_path, formula, platform, version, commit)
        except (ValueError, OSError, EOFError, tarfile.TarError) as error:
            raise ValueError(f"{platform}: {error}") from error
        digests[platform] = digest
    return digests


def release_snapshot(release, commit, assets):
    return (commit, release.get("published_at"),
            tuple((fingerprint(release, asset), asset.get("updated_at"))
                  for pair in assets.values() for asset in pair))


def update_formula(root, github, formula):
    path, text, block, current, current_digests = formula_state(root, formula)
    repository = formula["repository"]
    release = github.get(repository, "releases/latest")
    version = release_version(formula, release)
    require(version_key(version) >= version_key(current),
            f"Refusing downgrade from {current} to {version}")
    commit, assets = release_files(formula, release, version)
    with tempfile.TemporaryDirectory() as directory:
        digests = download_formula(github, formula, version, commit, assets, Path(directory))

    fresh = github.get(repository, "releases/latest")
    fresh_version = release_version(formula, fresh)
    fresh_commit, fresh_assets = release_files(formula, fresh, fresh_version)
    require(release_snapshot(release, commit, assets) == release_snapshot(fresh, fresh_commit, fresh_assets),
            "Release or assets changed during verification; rerun the updater")
    if version == current:
        require(digests == current_digests, "An existing version's asset changed; manual review required")
        print(f'{formula["token"]}: {current} already verified')
        return None

    pins = [f'    url "{archived_url(formula, version, platform)}"\n'
            f'    sha256 "{digests[platform]}"' for platform in TARGETS]
    updated = text[:block.start()] + f"  if OS.mac?\n{pins[0]}\n  else\n{pins[1]}\n  end" + text[block.end():]
    print(f'{formula["token"]}: {current} -> {version} (macOS ARM64 and Linux x86_64 verified)')
    return path, updated


def reconcile(root, github, check=False):
    changes = []
    for formula in load_formulae(root):
        try:
            change = update_formula(root, github, formula)
        except (ValueError, OSError, KeyError, TypeError) as error:
            raise ValueError(f'{formula["token"]}: {error}') from error
        if change:
            changes.append(change)
    if not check:
        for path, content in changes:
            with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as output:
                temporary = Path(output.name)
                try:
                    output.write(content)
                    output.close()
                    temporary.chmod(stat.S_IMODE(path.stat().st_mode))
                    os.replace(temporary, path)
                finally:
                    temporary.unlink(missing_ok=True)
    return len(changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify releases without writing Formulae")
    args = parser.parse_args()
    try:
        reconcile(Path(__file__).resolve().parent.parent, GitHub(), args.check)
    except (ValueError, OSError, KeyError, TypeError) as error:
        sys.exit(f"Formula update stopped: {error}")
