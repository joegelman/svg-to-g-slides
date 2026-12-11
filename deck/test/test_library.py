#!/usr/bin/env python3
"""Layout library: every built layout lays out the sample deck (fixtures/library-gallery.json, invented
content) without warnings or text collisions, inside the slide, from fields alone; the catalog agrees
with the code. Optional LibreOffice render.

    python3 deck/test/test_library.py [--render out_dir]
"""
import io
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "cloud")]

from PIL import Image  # noqa: E402
from pptx import Presentation  # noqa: E402

from deck import layouts as L  # noqa: E402
from deck import library as LIB  # noqa: E402
from deck import theme as T  # noqa: E402
from deck.build import build  # noqa: E402

ok = 0


def check(cond, what):
    global ok
    assert cond, what
    ok += 1


def png(w, h):
    buf = io.BytesIO()
    Image.new("RGB", (w, h), (230, 233, 238)).save(buf, "PNG")
    return buf.getvalue()


icons = None
if (ROOT / "cloud" / "data" / "icons.db").exists():
    import mcp_server as M
    icons = lambda n, c: M.deck_icon(n, c)  # noqa: E731

spec = json.loads((ROOT / "deck" / "test" / "fixtures" / "library-gallery.json").read_text())
want = ["cover"] + list(LIB.LAYOUTS)
check([c["id"] for c in LIB.CATALOG if c["status"] == "built"] == list(LIB.LAYOUTS), "catalog order = code")
check(all(c.get("fields") for c in LIB.CORE + LIB.CATALOG if c["status"] == "built"), "every built layout lists its fields")
check(set(c["id"] for c in LIB.CORE) == set(L.LAYOUT_NAMES) - set(LIB.LAYOUTS), "core catalog covers layouts.py")

for system, body in (("canon", 16), ("modular", 18)):
    theme = T.complete({"colors": {"accent1": "#0B57D0", "accent2": "#D93025", "accent3": "#188038", "text": "#1F1F1F"},
                        "fonts": {"heading": "Inter", "body": "Inter"}, "type": {"system": system, "body": body}}, name=system)
    pptx, rep = build(spec, theme, icon=icons, image=lambda src: png(1400, 900))
    kinds = [r["layout"] for r in rep["slides"]]
    check(kinds == want, f"{system}: inferred from fields {kinds}")
    real = [w for w in rep["warnings"] if "title:" not in w]  # long sample titles are the writer's to cut
    check(not real, f"{system}: no warnings {real}")
    collide = [u for u in rep["unslop"] if u["tell"] in ("overlapping_text", "accent_edge", "above_title")]
    check(not collide, f"{system}: no collisions, edges or pills {collide}")
    prs = Presentation(io.BytesIO(pptx))
    W, H = prs.slide_width, prs.slide_height
    for i, s in enumerate(prs.slides):
        outside = [sh.name for sh in s.shapes if sh.left < -12700 or sh.top < -12700 or sh.left + sh.width > W + 12700 or sh.top + sh.height > H + 12700]
        check(not outside, f"{system} slide {i + 1}: shapes off the slide {outside}")
    tr = [sh for sh in prs.slides[1].shapes if sh.name == "Tracker"]
    check(len(tr) == 1 and tr[0].shape_type != 6 and tr[0].text_frame.text.lower() == "summary" and not any(sh.name == "Tracker label" for sh in prs.slides[1].shapes),
          "tracker is plain text")
    if system == "canon":
        sizes = {round(r.font.size.pt) for sh in prs.slides[10].shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs if r.font.size}
        check(max(sizes) <= rep["title_size"], f"dilemma numbers no bigger than the title: {sizes}")
    if system == "canon":
        canon_rep = rep

# the sample deck has three of everything; unslop says so
check(any(u["tell"] == "forced_threes" for u in canon_rep["unslop"]), "forced threes found in the sample")

# an overfull layout says so rather than running off the slide
over = {"slides": [{"title": "x"}, {"title": "Too many findings", "findings": [{"headline": "word " * 30, "points": ["word " * 30] * 3}] * 5}]}
_, r2 = build(over, theme)
check(any("findings don't fit" in w for w in r2["warnings"]), f"overfull executive summary warns {r2['warnings']}")

if "--render" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--render") + 1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "library.pptx").write_bytes(pptx)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(out), str(out / "library.pptx")], capture_output=True, timeout=180)
    print("rendered to", out)

print(f"library: {ok} checks passed")
