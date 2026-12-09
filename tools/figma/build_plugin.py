"""Build the SVG to Slides Figma plugin into figma-plugin/build/ (load that folder's manifest in Figma).

    python3 tools/figma/build_plugin.py

Inlines the converter (cloud/static/icons/vendor/svg-convert.js and geo-ops.js, the same copy the
/icons pages use) into ui.html, because a plugin's UI can't load scripts from the network.
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "figma-plugin" / "src"
OUT = ROOT / "figma-plugin" / "build"
VENDOR = ROOT / "cloud" / "static" / "icons" / "vendor"

MANIFEST = {
    "name": "SVG to Slides",
    "id": "svg-to-slides-dev",  # replaced by the ID Figma assigns when the plugin is first published
    "api": "1.0.0",
    "main": "code.js",
    "ui": "ui.html",
    "editorType": ["figma"],
    "documentAccess": "dynamic-page",
    "networkAccess": {"allowedDomains": ["none"]},
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    conv = (VENDOR / "svg-convert.js").read_text() + "\n" + (VENDOR / "geo-ops.js").read_text()
    if "</script" in conv.lower():
        raise SystemExit("converter contains </script; cannot inline")
    ui = (SRC / "ui.html").read_text().replace("/*__CONVERTER__*/", conv)
    (OUT / "ui.html").write_text(ui)
    shutil.copy(SRC / "code.js", OUT / "code.js")
    manifest = dict(MANIFEST)
    keep = OUT / "manifest.json"
    if keep.exists():  # keep a real published ID once Joe has put it in
        old = json.loads(keep.read_text())
        if old.get("id") and old["id"] != MANIFEST["id"]:
            manifest["id"] = old["id"]
    keep.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{OUT}: ui.html {len(ui)//1024} KB, code.js, manifest.json (id {manifest['id']})")


if __name__ == "__main__":
    main()
