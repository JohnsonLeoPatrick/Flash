"""Publish metadata for Flash.ipa without running anything from the archive."""
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import sys
from zipfile import ZipFile

repo = "JohnsonLeoPatrick/Flash"
bundle = "io.github.johnsonleopatrick.flash"
source = Path("source.json")
base = f"https://raw.githubusercontent.com/{repo}/main"
icon = base + "/ios/App/BitChord/Assets.xcassets/FlashIcon.appiconset/Flash.png"
release = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
asset = next(a for a in release["assets"] if a["name"] == "Flash.ipa")
ipa = Path(sys.argv[2])
digest = hashlib.sha256(ipa.read_bytes()).hexdigest()
if release["draft"] or asset["digest"] != "sha256:" + digest or asset["size"] != ipa.stat().st_size:
    raise ValueError("Invalid release or IPA digest")
url = asset["browser_download_url"]
if not url.startswith(f"https://github.com/{repo}/releases/download/"):
    raise ValueError("Unexpected asset URL")
privacy = {}
entitlements = set()
with ZipFile(ipa) as archive:
    files = [f for f in archive.namelist() if re.fullmatch(r"Payload/[^/]+\.app/(PlugIns/[^/]+\.appex/)?Info\.plist", f)]
    for path in files:
        info = plistlib.loads(archive.read(path))
        if path.count("/") == 2:
            main = info
        for key, value in info.items():
            if "UsageDescription" in key:
                privacy[key] = value.replace("BitChord", "Flash")
        binary = archive.read(path[:-10] + info["CFBundleExecutable"])
        blobs = list(re.finditer(b"\\xfa\\xde\\x71\\x71", binary))
        for match in blobs:
            start = match.start()
            size = int.from_bytes(binary[start+4:start+8], "big")
            data = binary[start+8:start+size]
            if data.startswith(b"<?xml"):
                entitlements.update(plistlib.loads(data))
if main["CFBundleIdentifier"] != bundle or "com.apple.security.application-groups" not in entitlements:
    raise ValueError("Unexpected bundle or missing shared group")
version = main["CFBundleShortVersionString"]
def parts(v):
    return tuple(int(i) for i in v.split("."))
feed = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {
    "name": "Flash by Johnson", "identifier": bundle + ".source",
    "sourceURL": base + "/source.json", "iconURL": icon,
    "apps": [{"name": "Flash", "bundleIdentifier": bundle, "developerName": "Johnson",
              "localizedDescription": "Flash for iPhone. Play music, follow synced lyrics and share replay cards.",
              "iconURL": icon, "versions": []}], "news": []}
app = feed["apps"][0]
versions = app["versions"]
if versions and parts(version) < parts(versions[0]["version"]):
    raise ValueError("Refusing to roll back the feed")
entry = {"version": version, "buildVersion": main["CFBundleVersion"],
         "date": release["published_at"], "downloadURL": url, "size": asset["size"],
         "minOSVersion": main["MinimumOSVersion"], "localizedDescription": release["name"] or "Flash for iPhone"}
app["versions"] = [entry] + [v for v in versions if v["version"] != version]
app["appPermissions"] = {"entitlements": sorted(entitlements), "privacy": privacy}
source.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
