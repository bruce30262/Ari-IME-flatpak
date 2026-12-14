"""Generate the catalog Flatpak reads when installing a local bundle."""
import gzip
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

share = Path(sys.argv[1])
addon = "org.fcitx.Fcitx5.Addon.AriIME"
source = Path(__file__).parent / f"{addon}.metainfo.xml"
component = ET.parse(source).getroot()
version = component.find("releases/release").attrib["version"]
lock = json.loads((source.with_name("dependencies.lock")).read_text())
tag, sep, revision = version.partition("-")
if (component.findtext("id") != addon or component.findtext("extends") != "org.fcitx.Fcitx5"
        or f"v{tag}" != lock["ari"]["tag"] or not sep or not revision.isdecimal()):
    raise SystemExit("Unexpected extension ID, parent or release version")
meta = share / "metainfo" / source.name
meta.parent.mkdir(parents=True, exist_ok=True)
meta.write_bytes(source.read_bytes())
catalog = ET.Element("components", version="1.0")
catalog.append(component)
xml = ET.tostring(catalog, encoding="utf-8", xml_declaration=True)
output = share / "app-info/xmls" / f"{addon}.xml.gz"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(gzip.compress(xml, mtime=0))
print(version)
