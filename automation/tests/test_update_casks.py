import copy
import hashlib
import io
import json
from pathlib import Path
import plistlib
import re
import stat
import struct
import tempfile
import unittest
from unittest.mock import patch
import urllib.request
import zipfile

from automation.release_assets import GitHub, SafeRedirect, version_key
from automation.update_casks import cask_state, load_apps, reconcile, release_asset, validate_zip

ROOT = Path(__file__).resolve().parents[2]
APPS = {app["token"]: app for app in load_apps(ROOT)}
APP = APPS["mizu-pairrank"]


def make_zip(version="0.8.0", cpu=0x0100000C, app=None, extra=None, info_changes=None):
    app = app or APP
    info = {
        "CFBundleIdentifier": app["bundle_id"], "CFBundleShortVersionString": version,
        "CFBundlePackageType": "APPL", "CFBundleExecutable": app["token"],
    }
    info.update(info_changes or {})
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(app["app"] + "/Contents/Info.plist", plistlib.dumps(info))
        executable = zipfile.ZipInfo(app["app"] + "/Contents/MacOS/" + app["token"])
        executable.external_attr = (stat.S_IFREG | 0o755) << 16
        archive.writestr(executable, struct.pack("<IIIIIIII", 0xFEEDFACF, cpu, 0, 2, 0, 0, 0, 0))
        if extra:
            archive.writestr(*extra)
    return output.getvalue()


def make_release(data, version="0.8.0", app=None):
    app = app or APP
    tag = app["tag_prefix"] + version
    base = "https://github.com/" + app["repository"] + "/releases"
    name = app["asset"].format(version=version)
    return {
        "id": 123, "tag_name": tag, "draft": False, "prerelease": False,
        "published_at": "2026-10-01T12:00:00Z", "html_url": base + "/tag/" + tag,
        "assets": [{"id": 456, "name": name, "state": "uploaded", "size": len(data),
                    "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
                    "browser_download_url": base + "/download/" + tag + "/" + name}],
    }


class FakeGitHub:
    def __init__(self, data, release, fresh=None):
        self.data, self.release, self.fresh = data, release, fresh
        self.reads = self.downloads = 0

    def get(self, repository, endpoint):
        self.reads += 1
        return self.fresh if self.fresh is not None and self.reads > 1 else self.release

    def download(self, asset, path):
        self.downloads += 1
        path.write_bytes(self.data)
        return hashlib.sha256(self.data).hexdigest()


class TestUpdater(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "automation").mkdir()
        (self.root / "automation/apps.json").write_text(json.dumps({"apps": [APP]}))
        (self.root / "Casks").mkdir()
        self.cask = self.root / "Casks" / (APP["token"] + ".rb")
        self.original = (ROOT / "Casks" / (APP["token"] + ".rb")).read_text()
        # Keep fixtures stable after the real registered version advances.
        self.original = re.sub(r'^  version "[^"]+"$', '  version "0.7.0"', self.original, flags=re.M)
        self.original = re.sub(r'^  sha256 "[^"]+"$', '  sha256 "' + "0" * 64 + '"', self.original, flags=re.M)
        self.cask.write_text(self.original)

    def validate(self, data, version="0.8.0"):
        path = self.root / "asset.zip"
        path.write_bytes(data)
        validate_zip(path, APP, version)

    def test_numeric_version_order(self):
        self.assertGreater(version_key("0.10.0"), version_key("0.9.0"))
        for value in ("0.8.0-rc.1", "v0.8.0", "01.2.3", "1.2.3+build", "1.2.3\n", '1.2.3";system("x")'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                version_key(value)

    def test_manifest_allowlist(self):
        for key, value in (("repository", "someone-else/app"), ("token", "../../other"),
                           ("asset", "https://evil.test/{version}"), ("app", "../other.app"),
                           ("app", "Video/Trim Merger.app"), ("app", "Video\\Trim Merger.app"),
                           ("app", "Video\tTrim Merger.app"), ("app", 'Video "Trim".app')):
            app = dict(APP, **{key: value})
            (self.root / "automation/apps.json").write_text(json.dumps({"apps": [app]}))
            with self.subTest(key=key), self.assertRaises(ValueError):
                load_apps(self.root)

    def test_app_bundle_name_with_spaces(self):
        app = dict(APP, app="Video Trim Merger.app")
        (self.root / "automation/apps.json").write_text(json.dumps({"apps": [app]}))
        self.cask.write_text(self.original.replace(APP["app"], app["app"]))
        data = make_zip(app=app)
        github = FakeGitHub(data, make_release(data, app=app))
        self.assertEqual(reconcile(self.root, github, check=True), 1)

    def test_duplicate_manifest(self):
        (self.root / "automation/apps.json").write_text(json.dumps({"apps": [APP, APP]}))
        with self.assertRaises(ValueError):
            load_apps(self.root)

    def test_invalid_bundle_id_transition(self):
        app = APPS["video-trim-merger"]
        for fields in ({"next_bundle_id": "dev.mizu.new"}, {"next_bundle_id_from": "1.0.0"},
                       {"next_bundle_id": "bad id", "next_bundle_id_from": "1.0.0"},
                       {"next_bundle_id": app["bundle_id"], "next_bundle_id_from": "1.0.0"},
                       {"next_bundle_id": "dev.mizu.new", "next_bundle_id_from": "1.0.0-rc.1"},
                       {"next_bundle_id": "dev.mizu.new", "next_bundle_id_from": 1}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                (self.root / "automation/apps.json").write_text(json.dumps({"apps": [dict(app, **fields)]}))
                load_apps(self.root)

    def test_cask_contract_is_checked(self):
        self.cask.write_text(self.original.replace("depends_on arch: :arm64", "depends_on arch: :intel"))
        with self.assertRaises(ValueError):
            cask_state(self.root, APP)

    def test_cask_macos_dependency_supports_a_minimum_version(self):
        with_minimum = self.original.replace("depends_on :macos", "depends_on macos: :sonoma")
        self.cask.write_text(with_minimum)
        cask_state(self.root, APP)
        for stanza in ("depends_on :linux", "depends_on :macos\n  depends_on macos: :sonoma"):
            self.cask.write_text(self.original.replace("depends_on :macos", stanza))
            with self.subTest(stanza=stanza), self.assertRaises(ValueError):
                cask_state(self.root, APP)

    def test_valid_zip(self):
        self.validate(make_zip())

    def test_current_casks_require_current_bundle_ids(self):
        for token, old in (("mizu-pairrank", "dev.mizu.pairrank"),
                           ("youtube-playlist-metadata-editor", "io.github.mizucopo.youtube-playlist-metadata-editor")):
            with self.subTest(token=token):
                app = APPS[token]
                self.assertNotIn("next_bundle_id", app)
                version = cask_state(ROOT, app)[2]
                data = make_zip(version, app=app, info_changes={"CFBundleIdentifier": "dev.mizu." + token})
                validate_zip(io.BytesIO(data), app, version)
                data = make_zip(version, app=app, info_changes={"CFBundleIdentifier": old})
                with self.assertRaisesRegex(ValueError, "identity"):
                    validate_zip(io.BytesIO(data), app, version)

    def test_bundle_id_is_bound_to_release_version(self):
        for token, old, new, current, later_patch, first in (
            ("mizu-pairrank", "dev.mizu.pairrank", "dev.mizu.mizu-pairrank", "4.0.0", "4.0.1", "5.0.0"),
            ("youtube-playlist-metadata-editor", "io.github.mizucopo.youtube-playlist-metadata-editor",
             "dev.mizu.youtube-playlist-metadata-editor", "2.0.3", "2.0.4", "3.0.0"),
        ):
            app = dict(APPS[token], bundle_id=old, next_bundle_id=new, next_bundle_id_from=first)
            for version, expected in ((current, old), (later_patch, old), (first, new), ("10.0.0", new)):
                for identifier in (old, new, "dev.mizu.unrelated"):
                    with self.subTest(token=token, version=version, identifier=identifier):
                        data = make_zip(version, app=app, info_changes={"CFBundleIdentifier": identifier})
                        if identifier == expected:
                            validate_zip(io.BytesIO(data), app, version)
                        else:
                            with self.assertRaisesRegex(ValueError, "identity"):
                                validate_zip(io.BytesIO(data), app, version)

    def test_new_release_still_requires_matching_plist_version(self):
        data = make_zip("4.0.0", info_changes={"CFBundleIdentifier": "dev.mizu.mizu-pairrank"})
        with self.assertRaisesRegex(ValueError, "version mismatch"):
            self.validate(data, "5.0.0")

    def test_reconcile_uses_release_version_for_bundle_id(self):
        app = dict(APP, bundle_id="dev.mizu.pairrank", next_bundle_id="dev.mizu.mizu-pairrank",
                   next_bundle_id_from="5.0.0")
        (self.root / "automation/apps.json").write_text(json.dumps({"apps": [app]}))
        data = make_zip("5.0.0", app=app)
        with self.assertRaisesRegex(ValueError, "expected dev.mizu.mizu-pairrank 5.0.0"):
            reconcile(self.root, FakeGitHub(data, make_release(data, "5.0.0")))
        self.assertEqual(self.cask.read_text(), self.original)
        data = make_zip("5.0.0", info_changes={"CFBundleIdentifier": "dev.mizu.mizu-pairrank"})
        github = FakeGitHub(data, make_release(data, "5.0.0"))
        self.assertEqual(reconcile(self.root, github), 1)
        self.assertEqual(reconcile(self.root, github), 0)

    def test_wrong_architecture(self):
        with self.assertRaises(ValueError):
            self.validate(make_zip(cpu=0x01000007))

    def test_wrong_bundle_or_version(self):
        for changes in ({"CFBundleIdentifier": "invalid.app"}, {"CFBundleShortVersionString": "0.9.0"},
                        {"CFBundleExecutable": "../bad"}, {"CFBundlePackageType": "FMWK"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.validate(make_zip(info_changes=changes))

    def test_unsafe_paths(self):
        for name in ("../outside", "/absolute", "other.app/Contents/file", "mizu-pairrank.app/../outside",
                     "mizu-pairrank.app/./file", "mizu-pairrank.app\\outside", "mizu-pairrank.app/Contents//file"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.validate(make_zip(extra=(name, b"data")))

    def test_symbolic_link_rejected(self):
        link = zipfile.ZipInfo(APP["app"] + "/Contents/link")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ValueError):
            self.validate(make_zip(extra=(link, b"../../outside")))

    def test_duplicate_zip_entry_rejected(self):
        with self.assertWarns(UserWarning):
            data = make_zip(extra=(APP["app"] + "/Contents/Info.plist", b"second"))
        with self.assertRaises(ValueError):
            self.validate(data)

    def test_macos_case_collision_rejected(self):
        with self.assertRaisesRegex(ValueError, "collide"):
            self.validate(make_zip(extra=(APP["app"] + "/Contents/info.plist", b"different")))

    def test_missing_app(self):
        path = self.root / "asset.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("__MACOSX/._data", b"data")
        with self.assertRaises(KeyError):
            validate_zip(path, APP, "0.8.0")

    def test_uncompressed_limit(self):
        with patch("automation.update_casks.MAX_UNPACKED", 1), self.assertRaises(ValueError):
            self.validate(make_zip())

    def test_stable_published_release_required(self):
        release = make_release(make_zip())
        for field, value in (("draft", True), ("prerelease", True), ("published_at", None),
                             ("tag_name", "0.8.0-rc.1"), ("html_url", "https://evil.test/tag/0.8.0")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                release_asset(APP, dict(release, **{field: value}))

    def test_exact_asset_required(self):
        original = make_release(make_zip())
        for field, value in (("state", "new"), ("size", 0), ("digest", None),
                             ("digest", "sha256:not-a-hash"), ("browser_download_url", "https://evil.test/app.zip")):
            release = copy.deepcopy(original)
            release["assets"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                release_asset(APP, release)
        for assets in ([], original["assets"] * 2):
            with self.assertRaises(ValueError):
                release_asset(APP, dict(original, assets=assets))

    def test_only_two_lines_change(self):
        data = make_zip()
        self.assertEqual(reconcile(self.root, FakeGitHub(data, make_release(data))), 1)
        after = self.cask.read_text().splitlines()
        before = self.original.splitlines()
        self.assertEqual([i for i, pair in enumerate(zip(before, after)) if pair[0] != pair[1]], [1, 2])
        self.assertIn('  version "0.8.0"', after)
        self.assertIn(f'  sha256 "{hashlib.sha256(data).hexdigest()}"', after)

    def test_check_does_not_write(self):
        data = make_zip()
        self.assertEqual(reconcile(self.root, FakeGitHub(data, make_release(data)), check=True), 1)
        self.assertEqual(self.cask.read_text(), self.original)

    def test_repeat_is_noop(self):
        data = make_zip()
        release = make_release(data)
        reconcile(self.root, FakeGitHub(data, release))
        once = self.cask.read_text()
        self.assertEqual(reconcile(self.root, FakeGitHub(data, release)), 0)
        self.assertEqual(self.cask.read_text(), once)

    def test_no_downgrade(self):
        data = make_zip("0.6.0")
        github = FakeGitHub(data, make_release(data, "0.6.0"))
        self.assertEqual(reconcile(self.root, github), 0)
        self.assertEqual(github.downloads, 0)
        self.assertEqual(self.cask.read_text(), self.original)

    def test_same_version_replacement_rejected(self):
        data = make_zip("0.7.0")
        with self.assertRaisesRegex(ValueError, "existing version"):
            reconcile(self.root, FakeGitHub(data, make_release(data, "0.7.0")))
        self.assertEqual(self.cask.read_text(), self.original)

    def test_release_changed_during_download(self):
        data = make_zip()
        first = make_release(data)
        second = copy.deepcopy(first)
        second["assets"][0]["id"] += 1
        with self.assertRaisesRegex(ValueError, "changed during"):
            reconcile(self.root, FakeGitHub(data, first, second))
        self.assertEqual(self.cask.read_text(), self.original)

    def test_redirect_restrictions(self):
        handler = SafeRedirect()
        req = urllib.request.Request("https://github.com/mizucopo/mizu-pairrank/releases/download/0.8.0/app.zip")
        for url in ("http://github.com/file", "https://evil.test/file", "https://github.com:8443/file",
                    "https://user:password@github.com/file", "file:///tmp/file"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                handler.redirect_request(req, None, 302, "Found", {}, url)
        redirected = handler.redirect_request(req, None, 302, "Found", {},
                                             "https://release-assets.githubusercontent.com/file")
        self.assertEqual(redirected.full_url, "https://release-assets.githubusercontent.com/file")

    def test_download_byte_digest_and_size(self):
        data = make_zip()
        asset = make_release(data)["assets"][0]
        client = GitHub()
        with patch.object(client.asset_opener, "open", return_value=io.BytesIO(data)):
            self.assertEqual(client.download(asset, self.root / "a.zip"), hashlib.sha256(data).hexdigest())
        for bad in (dict(asset, size=len(data) - 1), dict(asset, size=len(data) + 1),
                    dict(asset, digest="sha256:" + "0" * 64)):
            with patch.object(client.asset_opener, "open", return_value=io.BytesIO(data)), self.assertRaises(ValueError):
                client.download(bad, self.root / "b.zip")


if __name__ == "__main__":
    unittest.main()
