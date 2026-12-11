#!/usr/bin/env python3
"""Grid and type module: the solved default, leading on the baseline, the canon sizes, the Brockmann
and Vignelli checks, and the grid as a slide element (one named group of guides in the PPTX).

    python3 deck/test/test_grid.py
"""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "cloud")]

from pptx import Presentation  # noqa: E402

from deck import grid as G  # noqa: E402
from deck import theme as T  # noqa: E402
from deck.build import build  # noqa: E402

ok = 0


def check(cond, what):
    global ok
    assert cond, what
    ok += 1


# --- leading sits on the baseline
check(G.leading(18) == 24 and G.leading(14) == 18 and G.leading(36, ratio=1.12) == 42, "leading rounds to whole units")
check(G.leading(11, half=True) == 15 and G.leading(12, half=True) == 15, "small type steps in half units")
check(all(G.leading(s) >= s * 1.12 - 1e-6 for s in range(8, 31)), "never tighter than 1.12 up to 30 pt")

# --- canon sizes: headings twice the body, subheads at body size, a floor for notes
c = G.canon_sizes(18)
check(c["title"] == 36 and c["subheading"] == 18 and c["body"] == 18 and c["display"] == 72 and c["caption"] >= 11, f"canon {c}")
check(G.canon_sizes(16)["title"] == 32 and G.canon_sizes(30)["display"] == 72, "display capped at 72")

# --- the solved default grid
g = G.Grid.make()
d = g.to_dict()
check(g.line == 24 and g.gutter == 24 and g.interval == 24 and g.unit == 6, f"lines {g.line}/{g.gutter}/{g.interval}/{g.unit}")
check(g.margin == {"top": 36, "right": 36, "bottom": 57, "left": 36} and d["type_area"] == [36, 36, 648, 312], f"margins {g.margin} {d['type_area']}")
check(abs(g.col_w - 32) < 1e-6 and g.row_h == 60 and g.row_h % g.unit == 0, f"column {g.col_w}, row {g.row_h}")
check(g.check() == [] and g.nests() == [1, 2, 3, 4, 6, 12], f"default passes {g.check()}")
x, y, w, h = g.field(3, 1, 3, 2)
check((x, y) == g.col(3)[:1] + (g.row(1)[0],) and h == 2 * 60 + 24 and abs(w - (3 * 32 + 2 * 24)) < 1e-6, "fields span columns and rows with their gutters")
check(g.snap_y(37) == 42 and g.snap_y(42) == 42 and g.snap_y(47, up=True) == 42, "snap to the baseline")
check(any("32" in f for f in G.Grid.make(rows=8).check()), "too many fields flagged")
check(any("interval" in f.lower() for f in G.Grid.make(interval_lines=0.5).check()), "interval under one line flagged")
check(G.Grid.make(width=1920, height=1080).unit == 8, "8 pt baseline on big slides")

# --- the theme carries the grid; canon type through the theme
th = T.complete({"colors": {"accent1": "#0066FF"}, "fonts": {"heading": "Inter", "body": "Inter"}, "type": {"system": "canon", "body": 16}}, name="Canon")
check(th["type"]["sizes"]["title"] == 32 and th["type"]["sizes"]["subheading"] == 16, f"canon theme sizes {th['type']['sizes']}")
check(th["grid"]["gutter"] == th["grid"]["line"] and th["grid"]["baseline"] == 6, f"theme grid {th['grid']}")
check(G.Grid.for_theme(th).area[1] == th["grid"]["margins"]["top"], "Grid.for_theme agrees with the theme")

# --- drawing: SVG and the slide element
svg = g.svg(("margins", "columns", "rows", "baseline"))
check(svg.startswith("<svg") and svg.count("<rect") == 12 + 4 + 1 and "<line" in svg, "SVG guides")
el = g.element(("margins", "columns"))
check(el["kind"] == "grid" and el["name"].startswith("Grid · 12 × 4") and len(el["rects"]) == 13 and not el["lines"], "grid element")
t = G.type_table(g, c)
check(t["body"]["leading"] == 24 and t["title"]["leading"] % 6 == 0, f"type table {t}")

# --- grid on slides: Google Slides guides (deck-wide), or a group of shapes when asked for
import re, zipfile  # noqa: E402
spec = {"grid": True, "slides": [
    {"title": "Cover", "subtitle": "x"},
    {"title": "A slide with the grid", "body": "Body text."},
    {"title": "Baseline too", "body": "Body.", "grid": {"show": ["baseline"]}},
    {"title": "No grid here", "body": "Body.", "grid": False},
    {"title": "Grid drawn as shapes", "body": "Body.", "grid": {"as": "shapes", "show": ["margins", "columns"]}}]}
pptx, rep = build(spec, th)
z = zipfile.ZipFile(io.BytesIO(pptx))
pres, view = z.read("ppt/presentation.xml").decode(), z.read("ppt/viewProps.xml").decode()
gl = re.search(r"<p15:sldGuideLst[^>]*>(.*?)</p15:sldGuideLst>", pres)
check(gl and "{EFAFB233-063F-42B5-8137-9DF3F51BA10A}" in pres, "guides in presentation.xml, in Slides' extension")
vert = re.findall(r'<p15:guide id="\d+" pos="(\d+)"', gl.group(1))
horz = re.findall(r'<p15:guide id="\d+" orient="horz" pos="(\d+)"', gl.group(1))
gx, gy = g.guides(("margins", "columns", "rows", "baseline"))
check(len(vert) == len(gx) == 24, f"{len(vert)} vertical guides: both edges of 12 columns")
check(len(horz) == len(gy) and len(gy) > 8, f"{len(horz)} horizontal guides: rows and baseline")
check(sorted(int(v) for v in vert) == sorted(round(x * 8) for x in gx), "positions in eighths of a point")
check(view.count("<p:guide ") == len(vert) + len(horz), "viewProps mirrors them")
check('pos="2160"' not in view or 270 in gy, "python-pptx's template centre guides are gone")
prs = Presentation(io.BytesIO(pptx))
grids = [[sh for sh in s.shapes if sh.name.startswith("Grid · ")] for s in prs.slides]
check(not any(grids[:4]), "guides aren't drawn on slides")
check(len(grids[4]) == 1 and grids[4][0].shape_type == 6 and len(grids[4][0].shapes) == 13, "as: shapes draws the group")
check(any("Slides guides" in n for n in rep["info"]), "the report says where the guides are")
none = build({"slides": [{"title": "No grid", "body": "x"}]}, th)[0]
check("<p:guide " not in zipfile.ZipFile(io.BytesIO(none)).read("ppt/viewProps.xml").decode(), "no grid, no guides at all")

print(f"grid: {ok} checks passed")
