#!/usr/bin/env python3
"""Reconcile allowlisted public releases without extracting or executing assets."""

import argparse
import json
from pathlib import Path, PurePosixPath
import plistlib
import re
import stat
import struct
import sys
import tempfile
import unicodedata
import zipfile

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation.release_assets import (
    GitHub, MAX_UNPACKED, OWNER, SHA, STABLE, fingerprint, release_asset as named_asset,
    release_version, require, version_key,
)


def load_apps(root):
    data = json.loads((root / "automation/apps.json").read_text())
    require(set(data) == {"apps"} and isinstance(data["apps"], list)
            and 0 < len(data["apps"]) <= 100, "Invalid app manifest")
    tokens, repositories = set(), set()
    fields = {"token", "repository", "tag_prefix", "asset", "app", "bundle_id"}
    transition = {"next_bundle_id", "next_bundle_id_from"}
    for app in data["apps"]:
        require(isinstance(app, dict) and set(app) in (fields, fields | transition),
                "Unexpected manifest fields")
        require(all(isinstance(v, str) for v in app.values()), "Manifest values must be strings")
        require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", app["token"]), "Invalid cask token")
        require(re.fullmatch(OWNER + r"/[a-z0-9][a-z0-9._-]*", app["repository"]),
                "Source repository is outside the owner allowlist")
        require(app["token"] not in tokens and app["repository"] not in repositories,
                "Duplicate app registration")
        tokens.add(app["token"])
        repositories.add(app["repository"])
        require(app["tag_prefix"] in ("", "v"), "Unsupported tag prefix")
        require(re.fullmatch(r"[a-zA-Z0-9._-]+-\{version\}-macos-arm64\.zip", app["asset"]),
                "Only versioned macOS ARM64 ZIP assets are supported")
        require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*(?: [a-zA-Z0-9._-]+)*\.app", app["app"]),
                "Invalid app name")
        for key in ("bundle_id", "next_bundle_id"):
            if key in app:
                require(re.fullmatch(r"[a-zA-Z0-9]+(?:[.-][a-zA-Z0-9]+)+", app[key]),
                        "Invalid bundle identifier")
        if "next_bundle_id" in app:
            version_key(app["next_bundle_id_from"])
            require(app["next_bundle_id"] != app["bundle_id"], "Bundle identifier must change")
    return data["apps"]


def cask_state(root, app):
    path = root / "Casks" / (app["token"] + ".rb")
    require(not path.is_symlink(), "Cask must not be a symbolic link")
    text = path.read_text()
    versions = re.findall(r'^  version "(' + STABLE + r')"$', text, re.M)
    hashes = re.findall(r'^  sha256 "(' + SHA + r')"$', text, re.M)
    require(len(versions) == len(hashes) == 1, "Cask needs one literal version and SHA-256")
    url = ("https://github.com/" + app["repository"] + "/releases/download/"
           + app["tag_prefix"] + "#{version}/" + app["asset"].replace("{version}", "#{version}"))
    lines = text.splitlines()
    for expected in (f'cask "{app["token"]}" do', f'  url "{url}"',
                     f'  app "{app["app"]}"', '  depends_on arch: :arm64'):
        require(lines.count(expected) == 1, "Cask no longer matches its registered contract")
    macos_dependencies = re.findall(r'^  depends_on (?::macos|macos: :[a-z_]+)$', text, re.M)
    require(len(macos_dependencies) == 1, "Cask needs one macOS dependency")
    return path, text, versions[0], hashes[0]


def release_asset(app, release):
    version = release_version(app, release)
    return version, named_asset(app, release, app["asset"].format(version=version))


def validate_zip(path, app, version):
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        require(0 < len(entries) <= 10000 and sum(i.file_size for i in entries) <= MAX_UNPACKED,
                "ZIP exceeds the entry or uncompressed-size limit")
        names = [entry.filename for entry in entries]
        require(len(names) == len(set(names)), "Duplicate ZIP entries")
        mac_names = [unicodedata.normalize("NFD", name.rstrip("/")).casefold() for name in names]
        require(len(mac_names) == len(set(mac_names)), "ZIP paths collide on a macOS filesystem")
        for entry in entries:
            name = entry.filename
            parts = PurePosixPath(name).parts
            require(name and not name.startswith("/") and "\\" not in name and "\x00" not in name
                    and ".." not in parts and "." not in name.split("/")
                    and parts[0] in (app["app"], "__MACOSX"), "Unexpected or unsafe ZIP path")
            require(entry.orig_filename == name
                    and name.rstrip("/") == PurePosixPath(name).as_posix(), "Non-canonical ZIP path")
            mode = entry.external_attr >> 16
            require(stat.S_IFMT(mode) in (0, stat.S_IFREG, stat.S_IFDIR),
                    "ZIP links and special files are not accepted")
            require(not entry.flag_bits & 1, "Encrypted ZIP entries are not accepted")
        info_name = app["app"] + "/Contents/Info.plist"
        info_entry = archive.getinfo(info_name)
        require(info_entry.file_size <= 1024 * 1024, "Oversized Info.plist")
        info = plistlib.loads(archive.read(info_entry))
        bundle_id = app["bundle_id"]
        if "next_bundle_id" in app and version_key(version) >= version_key(app["next_bundle_id_from"]):
            bundle_id = app["next_bundle_id"]
        require(info.get("CFBundleIdentifier") == bundle_id
                and info.get("CFBundleShortVersionString") == version
                and info.get("CFBundlePackageType") == "APPL",
                f"App identity or version mismatch for {app['token']} (expected {bundle_id} {version})")
        binary = info.get("CFBundleExecutable", "")
        require(isinstance(binary, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", binary),
                "Invalid executable name")
        executable = archive.getinfo(app["app"] + "/Contents/MacOS/" + binary)
        require(executable.file_size >= 32 and bool((executable.external_attr >> 16) & 0o111),
                "Expected an executable Mach-O file")
        with archive.open(executable) as stream:
            header = stream.read(32)
        magic, cpu, _, filetype = struct.unpack("<IIII", header[:16])
        require(magic == 0xFEEDFACF and cpu == 0x0100000C and filetype == 2,
                "Expected a thin ARM64 Mach-O executable")
        require(archive.testzip() is None, "ZIP integrity check failed")


def reconcile(root, github, check=False):
    changes = []
    for app in load_apps(root):
        path, text, current, current_sha = cask_state(root, app)
        release = github.get(app["repository"], "releases/latest")
        version, asset = release_asset(app, release)
        if version_key(version) < version_key(current):
            print(f'{app["token"]}: keep newer registered version {current}')
            continue
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "asset.zip"
            digest = github.download(asset, archive)
            validate_zip(archive, app, version)
        # Refuse an asset replacement or latest-release change during validation.
        fresh = github.get(app["repository"], "releases/latest")
        _, fresh_asset = release_asset(app, fresh)
        require(fingerprint(fresh, fresh_asset) == fingerprint(release, asset),
                "Release changed during verification; rerun the updater")
        if version == current:
            require(digest == current_sha, "An existing version's asset changed; manual review required")
            print(f'{app["token"]}: {current} already verified')
            continue
        updated = text.replace(f'  version "{current}"\n', f'  version "{version}"\n', 1)
        updated = updated.replace(f'  sha256 "{current_sha}"\n', f'  sha256 "{digest}"\n', 1)
        require(updated != text, "Cask update produced no change")
        changes.append((path, updated))
        print(f'{app["token"]}: {current} -> {version}')
    # Validate every app before writing any file, so failures are fail-closed.
    if not check:
        for path, content in changes:
            path.write_text(content)
    return len(changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify releases without writing casks")
    args = parser.parse_args()
    try:
        reconcile(Path(__file__).resolve().parent.parent, GitHub(), args.check)
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, plistlib.InvalidFileException) as error:
        raise SystemExit(f"Cask update stopped: {error}") from error
