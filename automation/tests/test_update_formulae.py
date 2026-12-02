import copy
import hashlib
import io
import json
from pathlib import Path
import struct
import tarfile
import tempfile
import unittest

from automation.update_formulae import (
    TARGETS, archived_url, asset_name, formula_state, load_formulae, reconcile,
)

FORMULA = {
    "token": "example",
    "repository": "mizucopo/example",
    "tag_prefix": "",
    "minimum_os": {"macos-arm64": "macOS 14.0", "linux-x86_64": "Linux x86_64, glibc 2.35"},
    "files": ["README.md", "docs/usage.md", "licenses/dependencies.json"],
}
COMMIT = "a" * 40
CURRENT = "2.0.1"
LATEST = "2.0.4"
MAC, LINUX = TARGETS


def make_archive(platform, version, metadata=None, binary_platform=None, extra=None, macos_major=14):
    if (binary_platform or platform) == MAC:
        header = struct.pack("<IIIIIIII", 0xFEEDFACF, 0x0100000C, 0, 2, 1, 24, 0, 0)
        commands = struct.pack("<IIIIII", 0x32, 24, 1, macos_major << 16, 0, 0)
        binary = (header + commands).ljust(64, b"\0")
    else:
        binary = bytearray(64)
        binary[:7] = b"\x7fELF\x02\x01\x01"
        struct.pack_into("<HHI", binary, 16, 3, 62, 1)
        struct.pack_into("<H", binary, 52, 64)
    info = {"schema": 1, "version": version, "target": TARGETS[platform], "commit": COMMIT,
            "minimum_os": FORMULA["minimum_os"][platform],
            "dirty": False, "binary_sha256": hashlib.sha256(binary).hexdigest()}
    info.update(metadata or {})
    files = {name: b"content" for name in [*FORMULA["files"], "DEPENDENCIES.txt", "LICENSE"]}
    files.update({"BUILD-INFO.json": json.dumps(info).encode(), FORMULA["token"]: binary})
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as archive:
        for name, data in files.items():
            member = tarfile.TarInfo(name)
            member.size = len(data)
            member.mode = 0o755 if name == FORMULA["token"] else 0o644
            archive.addfile(member, io.BytesIO(data))
        if extra is not None:
            archive.addfile(extra, io.BytesIO(b""))
    return output.getvalue()


class FakeGitHub:
    def __init__(self, version=LATEST, archives=None, bad_checksum=None):
        base = f'https://github.com/{FORMULA["repository"]}/releases'
        self.release = {"id": 123, "tag_name": version, "draft": False, "prerelease": False,
                        "published_at": "2026-11-01T00:00:00Z", "html_url": f"{base}/tag/{version}",
                        "target_commitish": COMMIT, "assets": []}
        self.fresh = None
        self.data = {}
        self.reads = 0
        self.endpoints = []
        for platform in TARGETS:
            name = asset_name(FORMULA, version, platform)
            archive = (archives or {}).get(platform) or make_archive(platform, version)
            digest = hashlib.sha256(archive).hexdigest()
            checksum = f"{digest}  {name}\n".encode() if platform != bad_checksum else b"wrong"
            for filename, data in ((name, archive), (name + ".sha256", checksum)):
                identifier = len(self.data) + 100
                self.data[identifier] = data
                self.release["assets"].append({
                    "id": identifier, "name": filename, "state": "uploaded", "size": len(data),
                    "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
                    "browser_download_url": f"{base}/download/{version}/{filename}",
                })

    def get(self, repository, endpoint):
        self.endpoints.append(endpoint)
        self.reads += 1
        return self.fresh if self.fresh is not None and self.reads > 1 else self.release

    def download(self, asset, path):
        data = self.data[asset["id"]]
        path.write_bytes(data)
        return hashlib.sha256(data).hexdigest()


class TestFormulaUpdater(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "automation").mkdir()
        (self.root / "automation/formulae.json").write_text(json.dumps({"formulae": [FORMULA]}))
        (self.root / "Formula").mkdir()
        self.path = self.root / "Formula" / (FORMULA["token"] + ".rb")
        mac_url = archived_url(FORMULA, CURRENT, MAC)
        linux_url = archived_url(FORMULA, CURRENT, LINUX)
        digest = "0" * 64
        self.original = f'''\
class Example < Formula
  if OS.mac?
    url "{mac_url}"
    sha256 "{digest}"
  else
    url "{linux_url}"
    sha256 "{digest}"
  end
end
'''
        self.path.write_text(self.original)

    def assert_refused(self, github, error):
        with self.assertRaisesRegex(ValueError, error):
            reconcile(self.root, github)
        self.assertEqual(self.path.read_text(), self.original)

    def test_dry_run_then_both_platforms_update_and_repeat_is_noop(self):
        github = FakeGitHub()
        self.assertEqual(reconcile(self.root, github, check=True), 1)
        self.assertEqual(self.path.read_text(), self.original)
        self.assertEqual(reconcile(self.root, github), 1)
        _, updated, block, version, digests = formula_state(self.root, FORMULA)
        self.assertEqual(version, LATEST)
        for platform, asset in zip(TARGETS, github.release["assets"][::2]):
            self.assertIn(asset["browser_download_url"], block[0])
            self.assertEqual(digests[platform], asset["digest"].removeprefix("sha256:"))
        self.assertEqual(len(set(updated.splitlines()) - set(self.original.splitlines())), 4)
        timestamp = self.path.stat().st_mtime_ns
        self.assertEqual(reconcile(self.root, github), 0)
        self.assertEqual(self.path.stat().st_mtime_ns, timestamp)

    def test_empty_manifest_leaves_formulae_untouched(self):
        (self.root / "automation/formulae.json").write_text('{"formulae": []}')
        github = FakeGitHub()
        self.assertEqual(load_formulae(self.root), [])
        self.assertEqual(reconcile(self.root, github, check=True), 0)
        self.assertEqual(reconcile(self.root, github), 0)
        self.assertEqual(github.endpoints, [])
        self.assertEqual(self.path.read_text(), self.original)

    def test_pinned_formula_checks_only_the_registered_tag(self):
        formula = {**FORMULA, "release_tag": LATEST}
        (self.root / "automation/formulae.json").write_text(json.dumps({"formulae": [formula]}))
        github = FakeGitHub()
        self.assertEqual(reconcile(self.root, github, check=True), 1)
        self.assertEqual(github.endpoints, [f"releases/tags/{LATEST}"] * 2)
        self.assertEqual(self.path.read_text(), self.original)

        self.assert_refused(FakeGitHub("2.0.5"), "Expected the registered Formula release tag")
        github = FakeGitHub()
        github.fresh = FakeGitHub("2.0.5").release
        self.assert_refused(github, "Expected the registered Formula release tag")
        self.assertEqual(github.endpoints, [f"releases/tags/{LATEST}"] * 2)

    def test_missing_archives_checksums_and_prereleases_are_refused(self):
        for asset in FakeGitHub().release["assets"]:
            with self.subTest(asset=asset["name"]):
                github = FakeGitHub()
                github.release["assets"].remove(next(x for x in github.release["assets"]
                                                      if x["name"] == asset["name"]))
                self.assert_refused(github, "Expected exactly one")
        github = FakeGitHub()
        github.release["prerelease"] = True
        self.assert_refused(github, "published and stable")

    def test_checksum_must_match_published_archive(self):
        self.assert_refused(FakeGitHub(bad_checksum=LINUX), "linux-x86_64: Official checksum")

    def test_metadata_and_architecture_mismatches_are_refused(self):
        for metadata in ({"version": CURRENT}, {"target": TARGETS[MAC]}, {"commit": "b" * 40},
                         {"minimum_os": "newer OS"}, {"binary_sha256": "0" * 64}):
            with self.subTest(metadata=metadata):
                archive = make_archive(LINUX, LATEST, metadata=metadata)
                self.assert_refused(FakeGitHub(archives={LINUX: archive}), "linux-x86_64: CLI build metadata")
        archive = make_archive(LINUX, LATEST, binary_platform=MAC)
        self.assert_refused(FakeGitHub(archives={LINUX: archive}), "x86-64 executable")
        archive = make_archive(MAC, LATEST, macos_major=15)
        self.assert_refused(FakeGitHub(archives={MAC: archive}), "Mach-O deployment version")

    def test_unsafe_or_gui_only_archives_are_refused(self):
        archive = make_archive(MAC, LATEST, extra=tarfile.TarInfo("../outside"))
        self.assert_refused(FakeGitHub(archives={MAC: archive}), "unsafe tar entry")
        archive = make_archive(MAC, LATEST, extra=tarfile.TarInfo("Build-info.json"))
        self.assert_refused(FakeGitHub(archives={MAC: archive}), "paths collide")
        output = io.BytesIO()
        with tarfile.open(fileobj=output, mode="w:gz") as tar:
            tar.addfile(tarfile.TarInfo("Game.app/Contents/Info.plist"))
        self.assert_refused(FakeGitHub(archives={MAC: output.getvalue()}), "required CLI archive files")

    def test_replaced_archive_or_checksum_during_verification_is_refused(self):
        for index in (0, 3):
            with self.subTest(index=index):
                github = FakeGitHub()
                github.fresh = copy.deepcopy(github.release)
                github.fresh["assets"][index]["id"] += 100
                self.assert_refused(github, "changed during verification")

    def test_republication_between_jobs_refuses_even_identical_bytes(self):
        github = FakeGitHub()
        path = self.root / "fingerprint"
        self.assertEqual(reconcile(self.root, github, fingerprint_file=path), 1)
        self.path.write_text(self.original)
        asset = github.release["assets"][0]
        github.data[999] = github.data[asset["id"]]
        asset["id"] = 999
        with self.assertRaisesRegex(ValueError, "changed since the candidate was prepared"):
            reconcile(self.root, github, expected_fingerprint=path.read_text().strip())
        self.assertEqual(self.path.read_text(), self.original)

    def test_downgrade_and_same_version_different_digest_are_refused(self):
        self.assert_refused(FakeGitHub("2.0.0"), "Refusing downgrade from 2.0.1 to 2.0.0")
        self.assert_refused(FakeGitHub(CURRENT), "existing version's asset changed")

    def test_formula_must_pin_a_single_version(self):
        old = archived_url(FORMULA, CURRENT, MAC)
        self.path.write_text(self.original.replace(old, archived_url(FORMULA, LATEST, MAC)))
        with self.assertRaisesRegex(ValueError, "must pin the same version"):
            reconcile(self.root, FakeGitHub())
