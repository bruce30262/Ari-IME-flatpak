"""Check the installed extension, bundle version, notices and private paths."""
import gzip
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

repo = Path(__file__).resolve().parents[1]
addon = "org.fcitx.Fcitx5.Addon.AriIME"
meta = f"{addon}.metainfo.xml"
version = ET.parse(repo / "flatpak" / meta).find("releases/release").attrib["version"]
name = f"fcitx5-ari-ime_{version}_x86_64.flatpak"
if Path(sys.argv[1]).name != name:
    raise SystemExit("Unexpected bundle filename")
listing = subprocess.check_output([
    "flatpak", "list", "--user", "--runtime", "--columns=application,version"
], text=True)
if f"{addon}\t{version}" not in listing.splitlines():
    raise SystemExit("Flatpak did not report the expected extension version")

root = Path(subprocess.check_output([
    "flatpak", "info", "--user", "--show-location", addon
], text=True).strip())
files = root / "files"
share = files / "share"
docs = share / "licenses/fcitx5-ari-ime"
for path in (files / "lib/fcitx5/ari-ime.so", files / "lib/ari-ime/libari-chewing.so.3",
             files / "bin/ari-ime-dict", files / "bin/ari-ime-convert-vchewing-dictionary",
             docs / "libchewing/COPYING", docs / "LICENSE", docs / "CHANGES",
             share / "fcitx5/ari-ime/context-model.md"):
    if not path.is_file() or not path.stat().st_size:
        raise SystemExit("Missing required file: " + path.name)
for patch in [*(repo / "patches").glob("*.patch"), repo / "patches/tray_icon.h"]:
    if (docs / patch.name).read_bytes() != patch.read_bytes():
        raise SystemExit("Mismatched packaged source: " + patch.name)
if (docs / "dependencies.lock").read_bytes() != (repo / "flatpak/dependencies.lock").read_bytes():
    raise SystemExit("Mismatched dependency lock")
if (share / "metainfo" / meta).read_bytes() != (repo / "flatpak" / meta).read_bytes():
    raise SystemExit("Mismatched AppStream metadata")
tag = json.loads((docs / "dependencies.lock").read_text())["ari"]["tag"]
if not version.startswith(tag.removeprefix("v") + "-"):
    raise SystemExit("Mismatched upstream version")

private = re.compile(rb"/(?:home|Users)/[^/\\\x00\r\n]+/|[A-Z]:[\\/]Users[\\/]|/tmp/tmp\.[a-z0-9]+/", re.I)
for path in [root / "metadata", *files.rglob("*")]:
    if path.is_symlink():
        raise SystemExit("Unexpected symlink in extension")
    if not path.is_file():
        continue
    data = path.read_bytes()
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    if private.search(data) or private.search(data.replace(b"\0", b"")):
        raise SystemExit("Private path in package (redacted)")
print(f"Verified {name}, installed version, package contents and paths")
