"""GitHub release and asset verification shared by Casks and Formulae."""

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

OWNER = "mizucopo"
MAX_DOWNLOAD = 128 * 1024 * 1024
MAX_UNPACKED = 512 * 1024 * 1024
STABLE = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
SHA = r"[0-9a-f]{64}"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def version_key(value):
    require(isinstance(value, str) and re.fullmatch(STABLE, value),
            "Only numeric, stable major.minor.patch versions are supported")
    return tuple(map(int, value.split(".")))


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlsplit(newurl)
        require(parsed.scheme == "https" and parsed.port in (None, 443)
                and parsed.username is None and parsed.password is None
                and parsed.hostname in {"github.com", "release-assets.githubusercontent.com",
                                        "objects.githubusercontent.com"},
                "Unexpected asset redirect destination")
        # Downloads are always anonymous; never forward an API credential.
        require("Authorization" not in req.headers, "Credentials cannot follow redirects")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("GitHub API redirects are not accepted")


class GitHub:
    def __init__(self):
        self.api_opener = urllib.request.build_opener(NoRedirect())
        self.asset_opener = urllib.request.build_opener(SafeRedirect())

    def get(self, repository, endpoint):
        url = f"https://api.github.com/repos/{repository}/{endpoint}"
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "mizucopo-homebrew-updater"}
        token = os.environ.get("GH_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        for attempt in range(3):
            try:
                with self.api_opener.open(urllib.request.Request(url, headers=headers), timeout=30) as response:
                    data = response.read(2 * 1024 * 1024 + 1)
                require(len(data) <= 2 * 1024 * 1024, "Oversized API response")
                return json.loads(data)
            except urllib.error.HTTPError as error:
                if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                    raise
            except (urllib.error.URLError, TimeoutError):
                if attempt == 2:
                    raise
            time.sleep(2 ** attempt)

    def download(self, asset, destination):
        request = urllib.request.Request(asset["browser_download_url"],
                                         headers={"User-Agent": "mizucopo-homebrew-updater"})
        digest, size = hashlib.sha256(), 0
        with self.asset_opener.open(request, timeout=60) as response, destination.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                size += len(chunk)
                require(size <= MAX_DOWNLOAD and size <= asset["size"], "Oversized asset download")
                output.write(chunk)
                digest.update(chunk)
        require(size == asset["size"], "Asset download size mismatch")
        require("sha256:" + digest.hexdigest() == asset["digest"], "Asset digest mismatch")
        return digest.hexdigest()


def release_version(app, release):
    require(isinstance(release, dict) and release.get("draft") is False
            and release.get("prerelease") is False and bool(release.get("published_at")),
            "Release must be published and stable")
    tag = release.get("tag_name", "")
    require(isinstance(tag, str) and tag.startswith(app["tag_prefix"]), "Unexpected release tag")
    version = tag[len(app["tag_prefix"]):]
    version_key(version)
    require(type(release.get("id")) is int and release["id"] > 0, "Invalid release ID")
    base = f'https://github.com/{app["repository"]}/releases'
    require(release.get("html_url") == base + "/tag/" + tag, "Unexpected release URL")
    return version


def release_asset(app, release, name):
    tag = release["tag_name"]
    base = f'https://github.com/{app["repository"]}/releases'
    assets = [asset for asset in release.get("assets", []) if asset.get("name") == name]
    require(len(assets) == 1, "Expected exactly one registered release asset")
    asset = assets[0]
    require(type(asset.get("id")) is int and asset["id"] > 0
            and asset.get("state") == "uploaded"
            and type(asset.get("size")) is int and 0 < asset["size"] <= MAX_DOWNLOAD,
            "Release asset is incomplete or oversized")
    require(asset.get("browser_download_url") == base + "/download/" + tag + "/" + name,
            "Asset URL does not match the allowlisted repository, version and filename")
    require(isinstance(asset.get("digest"), str) and re.fullmatch("sha256:" + SHA, asset["digest"]),
            "GitHub must supply a SHA-256 asset digest")
    return asset


def fingerprint(release, asset):
    return (release["id"], release["tag_name"], asset["id"], asset["size"],
            asset["digest"], asset["browser_download_url"])
