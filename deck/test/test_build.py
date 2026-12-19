#!/usr/bin/env python3
"""Deck builder checks: fitting against Google Slides' own measurements, the PPTX rules from the
fidelity probe, every layout, variation and overflow reports. Optional LibreOffice render.

    python3 deck/test/test_build.py [--render out_dir]

Needs python-pptx, fontTools, brotli, Pillow, Inkscape (icons) and the npm registry for fonts
(cached in ~/.cache/svgslides-fonts). Icons come from cloud/data/icons.db when it exists.
"""
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "cloud")]

from PIL import Image, ImageDraw  # noqa: E402
from pptx import Presentation  # noqa: E402

from deck import theme as T  # noqa: E402
from deck.build import build  # noqa: E402
from deck.fit import Style, fit, measure, paragraphs, wrap_lines  # noqa: E402
from deck.fontfiles import face, run_font  # noqa: E402

ok = 0


def check(cond, what):
    global ok
    assert cond, what
    ok += 1


# --- fitting, against a Google Slides PDF export of the probe deck (Dec 11, 2026)
inter = face("Inter", 400)
check(abs(inter.line - 1.21) < 0.01, f"Inter line height {inter.line}")
check(abs(face("Overpass", 700).line - 1.267) < 0.01, "Overpass line height")
for s, google in (("Line spacing 0.9. A paragraph long enough to", 301.4), ("wrap onto a second and third line so the", 265.2)):
    ours = inter.width(s, 14)
    check(abs(ours - google) / google < 0.002, f"Inter width with kerning {ours:.1f} vs Google {google}")
# Titles from the release-notes deck built with build_deck (Dec 11), widths from Google's PDF export
i6 = face("Inter", 600)
check(len(i6.kern) > 1000, "kerning pairs read from GPOS")
for s, google in (("Write the headline in the user's words", 637.2), ("Two formats, two readers", 431.9), ("Conventions that make a changelog", 604.2)):
    check(abs(i6.width(s, 35) - google) / google < 0.002, f"Inter 600 width {i6.width(s, 35):.1f} vs Google {google}")
check(abs(face("Overpass", 700).width("Text controls", 24) - 144.7) / 144.7 < 0.002, "Overpass 700 width with kerning")
check(measure(paragraphs("Write the headline in the user's words"), Style("Inter", 600, 35, lh=1.1), 648)[1] == 1,
      "a title that fills 98% of its box stays on one line, as in Slides")
v = face("Verdana", 400)
check(not v.exact and abs(v.width("Verdana 14: the quick brown fox", 14) - 230.9) < 4, "Verdana estimated from a stand-in")
para = paragraphs("Line spacing 0.9. A paragraph long enough to wrap onto a second and third line so the leading shows.")
check(measure(para, Style("Inter", 400, 14, lh=1.089), 310)[1] == 3, "wraps like Slides: 3 lines")
shrink = paragraphs("Shrink on overflow: this text is far too long for its box and should be scaled down to fit inside it.")
check(measure(shrink, Style("Inter", 400, 18, lh=1.21), 150)[1] == 7, "wraps like Slides: 7 lines")
f = fit(shrink, Style("Inter", 400, 18, lh=1.21), 150, 60, [18, 16, 14, 12, 11])
check(f.fits and f.size == 12, f"fit picks the largest size that fits: {f}")
f = fit(shrink, Style("Inter", 400, 18, lh=1.21), 150, 20, [12, 11])
check(not f.fits and 0 < f.budget < f.chars, f"overflow gives a budget: {f}")
check(run_font("Overpass", 600) == ("Overpass SemiBold", False) and run_font("Inter", 700) == ("Inter", True), "weights as Slides reads them")

# --- a theme and assets
theme = T.complete({"colors": {"accent1": "#0066FF", "text": "#1C1E22"}, "fonts": {"heading": "Overpass", "body": "Inter"},
                    "type": {"ratio": 1.25}}, name="Test Brand")
theme["fonts"]["heading"]["weight"] = 600
icons = None
if (ROOT / "cloud" / "data" / "icons.db").exists():
    import mcp_server as M
    icons = lambda n, c: M.deck_icon(n, c)  # noqa: E731


def photo(w, h, seed):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=(20 + seed * 30, 60 + y * 120 // h, 160))
    d.ellipse([w * 0.6, h * 0.15, w * 0.85, h * 0.5], fill=(255, 196, 60))
    buf = io.BytesIO()
    im.save(buf, "JPEG")
    return buf.getvalue()


IMAGES = {"photo:wide": photo(1600, 1000, 1), "photo:tall": photo(900, 1400, 2)}
spec = {"slides": [
    {"eyebrow": "Test", "title": "A deck from content", "subtitle": "Every layout, once.", "meta": "svgslid.es"},
    {"layout": "section", "number": 1, "title": "Section", "lead": "A divider."},
    {"layout": "statement", "statement": "One big sentence.", "support": "And a line under it."},
    {"title": "Bullets", "bullets": ["One", {"text": "Two", "sub": ["Two a"]}, "Three **bold**"]},
    {"title": "Bullets with an aside", "bullets": ["One", "Two"], "aside": "Remember this.", "icon": "ruler"},
    {"title": "Two columns", "columns": [{"title": "Left", "text": "Text."}, {"title": "Right", "bullets": ["A", "B"]}]},
    {"title": "Text and picture", "body": "Body.", "image": "photo:wide"},
    {"title": "Picture flips", "body": "Body.", "image": "photo:tall"},
    {"title": "Cards", "items": [{"icon": "gauge", "title": "Fast", "text": "Short."}, {"icon": "layers", "title": "Layered", "text": "Short."},
                                 {"icon": "type", "title": "Typed", "text": "Short."}]},
    {"title": "More cards", "items": [{"icon": "gauge", "title": "Fast", "text": "Short."}, {"icon": "layers", "title": "Layered", "text": "Short."},
                                      {"icon": "type", "title": "Typed", "text": "Short."}]},
    {"title": "Stats", "stats": [{"value": "550,000", "label": "icons"}, {"value": "20", "label": "features tested"}]},
    {"title": "Process", "steps": [{"title": "One", "text": "First."}, {"title": "Two", "text": "Second."}, {"title": "Three", "text": "Third."}]},
    {"title": "Comparison", "columns": [{"title": "Before", "points": ["Slow"]}, {"title": "After", "points": ["Fast"], "highlight": True}]},
    {"quote": "A quote.", "by": "Someone", "role": "Role"},
    {"title": "Agenda", "agenda": ["One", "Two", "Three"]},
    {"title": "Chart", "chart": {"data": [{"label": "A", "value": 3}, {"label": "B", "value": 7}], "unit": "%"}, "takeaway": "B wins."},
    {"title": "Thanks", "cta": "svgslid.es", "notes": "Close."},
]}
pptx, report = build(spec, theme, icon=icons, image=IMAGES.get)
kinds = [s["layout"] for s in report["slides"]]
check(kinds == ["cover", "section", "statement", "bullets", "bullets", "two_column", "text_image", "text_image", "cards", "cards",
                "stats", "process", "comparison", "quote", "agenda", "chart", "closing"], f"layouts {kinds}")
check(report["warnings"] == ["slide 6: third text-heavy slide in a row; consider cards, stats or an image."],
      f"only the text-heavy run is flagged: {report['warnings']}")
v = {s["n"]: s.get("variant") for s in report["slides"]}
check(v[7] == "right" and v[8] == "left", "text_image alternates sides")
check(v[9] != v[10], f"consecutive card slides vary: {v[9]} / {v[10]}")

prs = Presentation(io.BytesIO(pptx))
z = zipfile.ZipFile(io.BytesIO(pptx))
xml = {n: z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".xml")}
check(len(prs.slides) == len(spec["slides"]), "slide count")
names = [l.name for l in prs.slide_layouts]
check(names[:6] == ["Cover", "Title and Body", "Section", "Two Column", "Title Only", "Blank"], "six named base layouts")
check(all(re.fullmatch(r"[A-Z][a-z ]+ \d+", n) for n in names[6:]) and len(names) > 6, f"a layout per slide geometry: {names[6:]}")
used = {s.slide_layout.name for s in prs.slides}
check(len(used) > 6, f"slides use their own layouts: {sorted(used)}")
for lay in prs.slide_layouts:
    for ph in lay.placeholders:
        check(ph.width and ph.width > 0 and ph.left is not None and ph.height > 0, f"{lay.name}/{ph.name} has full geometry")
theme_xml = next(x for n, x in xml.items() if n.startswith("ppt/theme/"))
check('name="Test Brand"' in theme_xml.split(">")[1], "theme named")
check("outerShdw" not in theme_xml and "sp3d" not in theme_xml, "theme has no shadow or bevel effects")
slides_xml = [x for n, x in xml.items() if re.match(r"ppt/slides/slide\d+\.xml$", n)]
check(all("<p:style>" not in x for x in slides_xml), "no default shape styles")
check(all('val="tx2"' not in x and 'val="bg2"' not in x for x in slides_xml), "no tx2/bg2 references")
check(any('<a:schemeClr val="accent1"/>' in x for x in slides_xml), "theme-linked accent fills")
check(all("normAutofit" not in x for x in slides_xml), "no shrink-on-overflow left to Slides")
anchors = {"t": 0, "ctr": 0, "b": 0}
for x in slides_xml:  # resize-to-fit on top-anchored text boxes only; insets 0 everywhere
    for sp in re.findall(r"<p:sp>.*?</p:sp>", x, re.S):
        bp = re.search(r"<a:bodyPr ([^>]*?)/?>(.*?)(?:</a:bodyPr>|$)", sp, re.S)
        if not bp or "<a:t>" not in sp:
            continue
        attrs, inner = bp.groups()
        a = re.search(r'anchor="(\w+)"', attrs)
        a = a.group(1) if a else "t"
        anchors[a] = anchors.get(a, 0) + 1
        check(all(f'{k}="0"' in attrs for k in ("lIns", "tIns", "rIns", "bIns")), f"zero insets: {attrs}")
        want = "spAutoFit" if a == "t" else "noAutofit"
        check(f"<a:{want}/>" in inner, f"anchor {a} → {want}: {inner[:60]}")
check(anchors["t"] > 0 and anchors["ctr"] + anchors["b"] > 0, f"both autofit cases covered: {anchors}")
for x in slides_xml:  # table cells never resize
    for tc in re.findall(r"<a:tc>.*?</a:tc>", x, re.S):
        check("spAutoFit" not in tc, "table cells keep noAutofit")
master_xml = next(x for n, x in xml.items() if n.startswith("ppt/slideMasters/"))
check('typeface="Overpass SemiBold"' in master_xml, "heading weight 600 written as SemiBold, once, on the master title")
check('typeface="+mn-lt"' in master_xml, "master body style uses the theme's body font")
# Theme ties (import probes): every text element is a placeholder on its slide's layout; runs in the master's
# family carry an rPr but no font, so a change to the master's fonts reaches them.
for x in slides_xml:
    for sp in re.findall(r"<p:sp>.*?</p:sp>", x, re.S):
        if "<a:t>" in sp:
            check("<p:ph" in sp, f"text is a placeholder: {re.search(r'name=\"([^\"]*)', sp).group(1)}")
    for r in re.findall(r"<a:r>(.*?)</a:r>", x, re.S):
        check(r.startswith("<a:rPr"), "every run has an rPr (without one Slides stamps every property)")
title_runs = [r for x in slides_xml for sp in re.findall(r"<p:sp>.*?</p:sp>", x, re.S) if '<p:ph type="title"' in sp
              for r in re.findall(r"<a:r>(.*?)</a:r>", sp, re.S)]
check(title_runs and all("<a:latin" not in r for r in title_runs), "title runs take the master's font")
inter = [r for x in slides_xml for r in re.findall(r"<a:r>(.*?)</a:r>", x, re.S) if "<a:latin" not in r]
check(len(inter) > 20, f"{len(inter)} runs tied to the master")
check(report["fonts"]["tied_runs"] > 0 and all(f.startswith("Overpass") for f in report["fonts"]["pinned_fonts"]),
      f"only heading-font text off the title keeps its own font: {report['fonts']}")
layout_xml = [x for n, x in xml.items() if n.startswith("ppt/slideLayouts/")]
check(all("<a:latin" not in x for x in layout_xml), "no font set on any layout (it would pin the text to the layout)")
idx = [int(i) for x in slides_xml for i in re.findall(r'<p:ph type="body" idx="(\d+)"', x)]
check(idx and min(idx) >= 20, "body placeholders numbered from 20 (10-12 are date, footer, slide number)")
check(all("Click to" not in x for x in slides_xml), "no empty placeholders")
for x in slides_xml:  # every paragraph end mark matches its runs' weight (Slides reads b="0" Overpass as 400)
    for p_ in re.findall(r"<a:p>.*?</a:p>", x, re.S):
        runs = re.findall(r'<a:rPr [^>]*b="(\d)"[^>]*>.*?<a:latin typeface="([^"]+)"', p_, re.S)
        end = re.search(r'<a:endParaRPr [^>]*b="(\d)"[^>]*>\s*<a:latin typeface="([^"]+)"', p_, re.S)
        if runs and end:
            check(runs[-1] == end.groups(), f"end mark weight matches the last run: {runs[-1]} vs {end.groups()}")
check(prs.slides[-1].notes_slide.notes_text_frame.text == "Close.", "speaker notes")
if icons:
    card = prs.slides[8]
    check(sum(1 for sh in card.shapes if sh.shape_type == 6) == 3, "icons are shape groups")
    check('<a:schemeClr val="accent1"/>' in slides_xml[0] or any(x.count('schemeClr val="accent1"') > 3 for x in slides_xml), "icon fills linked to accent1")
W, H = prs.slide_width, prs.slide_height
for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.left is None:
            continue
        check(sh.left >= -1 and sh.top >= -1 and sh.left + sh.width <= W + 1 and sh.top + sh.height <= H + 1,
              f"slide {i} {sh.name} inside the slide")
# titles share one size across content slides
sizes = set()
for s, kind in zip(prs.slides, kinds):
    t = s.shapes.title
    if kind not in ("cover", "section", "statement", "quote", "closing") and t is not None and t.text_frame.paragraphs[0].runs:
        sizes.add(t.text_frame.paragraphs[0].runs[0].font.size.pt)
check(len(sizes) == 1, f"one title size for content slides: {sizes}")

# --- overflow: copy that can't fit is reported with a budget, and long card text falls back to another arrangement
long = {"slides": [{"title": "Cover"}, {"title": "Too long", "items": [{"title": "Card", "text": "word " * 150}] * 4}]}
_, rep = build(long, theme)
check(rep["warnings"] and "about" in rep["warnings"][0] and "characters" in rep["warnings"][0], f"budget in warnings: {rep['warnings']}")
four = {"slides": [{"title": "Cover"}, {"title": "Four", "items": [{"title": t, "text": "One short line."} for t in
                                                                   ("What changed", "Why it matters", "Who it's for", "What to do next")]}]}
_, rep = build(four, theme)
check(rep["slides"][1]["variant"] == "grid", f"four cards whose headings wrap in one row go to a 2×2 grid: {rep['slides'][1]}")
six = {"slides": [{"title": "Cover"}, {"title": "Six", "items": [{"title": f"Card {i}", "text": "A sentence of medium length that wraps twice."} for i in range(6)]}]}
_, rep = build(six, theme)
check(rep["slides"][1]["variant"] in ("grid", "rows"), "six cards use a grid or rows")

# --- a dark theme keeps text readable
dark = T.complete({"colors": {"background": "#0B0F17", "text": "#E8ECF3", "accent1": "#7C5CFF"}}, name="Dark")
pptx2, rep2 = build({"slides": spec["slides"][:4]}, dark, image=IMAGES.get)
check(not rep2["warnings"], f"dark theme builds: {rep2['warnings']}")

if "--render" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--render") + 1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "all-layouts.pptx").write_bytes(pptx)
    r = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(out), str(out / "all-layouts.pptx")],
                       capture_output=True, timeout=240)
    pages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(out / "all-layouts.pdf")], capture_output=True, text=True).stdout).group(1))
    check(pages == len(spec["slides"]), "LibreOffice renders every slide")

print(f"deck builder: {ok} checks passed")
