#!/usr/bin/env python3
"""PPTX → Google Slides fidelity probe.

Builds one .pptx that exercises what a Claude-to-Slides deck builder would put in a file: a theme
(colors, heading and body fonts), master and layouts, a type specimen, text controls (letter
spacing, line spacing, bullets, caps, autofit), vector icons and a logo from the SVG converter,
theme-colored shapes, a chart drawn as shapes with real text labels, a native PowerPoint chart,
a table, a cropped photo, and speaker notes. Import it into Drive as Google Slides, then read it
back (Slides API + thumbnails) to see which of these survive.

    python3 tools/deck/probe.py out/probe.pptx

Needs python-pptx, lxml, Pillow; Inkscape for the stroked icons (as on the server).
"""
import copy, io, re, sys, tempfile
from pathlib import Path

from lxml import etree
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import svg_to_slides as S  # noqa: E402

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
W, H = 9144000, 5143500  # 16:9, 720 × 405 pt

# A test brand with choices that show up when they're lost.
THEME = {
    "name": "Probe Brand",
    "colors": {"dk1": "1C1E22", "lt1": "FFFFFF", "dk2": "0B3D91", "lt2": "F4F1EA",
               "accent1": "1A73E8", "accent2": "F9AB00", "accent3": "0F9D58", "accent4": "EA4335",
               "accent5": "9334E6", "accent6": "00897B", "hlink": "1A73E8", "folHlink": "9334E6"},
    "heading": "Overpass", "body": "Inter",
}
INK = THEME["colors"]["dk1"]


def rgb(h):
    return RGBColor.from_string(h)


# ---------------------------------------------------------------- theme, master, layouts

def apply_theme(prs):
    part = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(part.blob)
    ns = {"a": A}
    cs = root.find(".//a:clrScheme", ns)
    cs.set("name", THEME["name"])
    for key, val in THEME["colors"].items():
        el = cs.find(f"a:{key}", ns)
        for c in list(el):
            el.remove(c)
        etree.SubElement(el, f"{{{A}}}srgbClr").set("val", val)
    fs = root.find(".//a:fontScheme", ns)
    fs.set("name", THEME["name"])
    fs.find("a:majorFont/a:latin", ns).set("typeface", THEME["heading"])
    fs.find("a:minorFont/a:latin", ns).set("typeface", THEME["body"])
    part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def fit_layouts_16x9(prs):
    """The default template is 4:3 (10 × 7.5 in); squeeze master and layout placeholders to 16:9."""
    k = H / 6858000
    for owner in [prs.slide_master, *prs.slide_layouts]:
        for sp in owner.shapes:
            if sp.top is not None and sp.height is not None:
                sp.top, sp.height = Emu(round(sp.top * k)), Emu(round(sp.height * k))
    names = {"Title Slide": "Probe Title", "Title and Content": "Probe Content", "Section Header": "Probe Section",
             "Two Content": "Probe Two Column", "Title Only": "Probe Title Only", "Blank": "Probe Blank"}
    for lay in prs.slide_layouts:
        csld = lay._element.find(qn("p:cSld"))
        if csld.get("name") in names:
            csld.set("name", names[csld.get("name")])


def layout(prs, name):
    return next(l for l in prs.slide_layouts if l.name == name)


# ---------------------------------------------------------------- helpers

def text(slide, x, y, w, h, runs, size=14, font=None, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=None, spc=None, autofit=None, wrap=True, name=None):
    """runs: str, or list of paragraphs, each a str or a list of (text, {font,size,bold,italic,color,spc,cap,baseline}) runs."""
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if autofit == "shrink":
        tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    elif autofit == "grow":
        tf.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
    else:
        tf.auto_size = MSO_AUTO_SIZE.NONE
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.line_spacing = spacing
        for t, st in (para if isinstance(para, list) else [(para, {})]):
            r = p.add_run()
            r.text = t
            f = r.font
            f.size = Pt(st.get("size", size))
            if st.get("font", font):
                f.name = st.get("font", font)
            f.bold = st.get("bold", bold)
            f.italic = st.get("italic", False)
            f.color.rgb = rgb(st.get("color", color))
            rpr = r._r.get_or_add_rPr()
            if st.get("spc", spc) is not None:
                rpr.set("spc", str(int(st.get("spc", spc) * 100)))  # hundredths of a point
            if st.get("cap"):
                rpr.set("cap", st["cap"])
            if st.get("baseline"):
                rpr.set("baseline", str(st["baseline"]))
            if st.get("underline"):
                f.underline = True
    return tb


def bullets(tb, levels):
    """Custom bullet characters and colors per level on an existing text box."""
    chars = {0: ("•", "1A73E8"), 1: ("–", "F9AB00"), 2: ("›", "0F9D58")}
    for p in tb.text_frame.paragraphs:
        lvl = levels.pop(0) if levels else 0
        p.level = lvl
        ppr = p._p.get_or_add_pPr()
        ppr.set("marL", str(int(Pt(18 + 18 * lvl))))
        ppr.set("indent", str(int(-Pt(14))))
        ch, col = chars[lvl]
        for tag in ("a:buClr", "a:buChar"):
            for old in ppr.findall(qn(tag)):
                ppr.remove(old)
        bc = etree.SubElement(ppr, qn("a:buClr"))
        etree.SubElement(bc, qn("a:srgbClr")).set("val", col)
        etree.SubElement(ppr, qn("a:buChar")).set("char", ch)


def svg_group(slide, svg_text, x, y, w, h, name):
    """Converter shapes for an SVG, grouped and fitted into a box (points)."""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "in.svg"
        f.write_text(svg_text)
        norm = S._inkscape_normalize(f)
        root = S.ET.parse(norm).getroot()
    vb = [float(v) for v in re.split(r"[\s,]+", root.get("viewBox", "0 0 100 100").strip())]
    grads = S.extract_gradients(root)
    paths = list(S.collect(root, gradients=grads, vb=tuple(vb)))
    tree = slide.shapes._spTree
    before = len(tree)
    S.add_shapes(slide, paths, *vb)
    added = list(tree)[before:]
    # add_shapes centers at 85% of the module's slide size; map that region into the box.
    aspect = vb[2] / vb[3]
    if aspect >= S.SLIDE_W / S.SLIDE_H:
        sw = round(S.SLIDE_W * 0.85); sh = round(sw / aspect)
    else:
        sh = round(S.SLIDE_H * 0.85); sw = round(sh * aspect)
    ox, oy = (S.SLIDE_W - sw) // 2, (S.SLIDE_H - sh) // 2
    bw, bh = (Pt(w), Pt(w) / aspect) if aspect >= w / h else (Pt(h) * aspect, Pt(h))
    bx, by = Pt(x) + (Pt(w) - bw) / 2, Pt(y) + (Pt(h) - bh) / 2
    grp = etree.fromstring(
        f'<p:grpSp xmlns:p="{P}" xmlns:a="{A}"><p:nvGrpSpPr><p:cNvPr id="0" name="{name}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="{int(bx)}" y="{int(by)}"/><a:ext cx="{int(bw)}" cy="{int(bh)}"/>'
        f'<a:chOff x="{ox}" y="{oy}"/><a:chExt cx="{sw}" cy="{sh}"/></a:xfrm></p:grpSpPr></p:grpSp>')
    for el in added:
        tree.remove(el)
        grp.append(el)
    tree.append(grp)
    renumber(slide)
    return len(paths)


def renumber(slide):
    for i, el in enumerate(slide.shapes._spTree.iter(qn("p:cNvPr")), start=2):
        el.set("id", str(i))


def notes(slide, t):
    slide.notes_slide.notes_text_frame.text = t


def label(slide, t, y=380):
    text(slide, 36, y, 648, 14, t, size=8, font="Inter", color="80868B")


# ---------------------------------------------------------------- content

LUCIDE = {  # Lucide (ISC), stroke icons: the converter outlines the strokes
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "shield-check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "headset": '<path d="M3 11h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-5Zm0 0a9 9 0 1 1 18 0m0 0v5a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3Z"/><path d="M21 16v2a4 4 0 0 1-4 4h-5"/>',
    "piggy-bank": '<path d="M11 17h3v2a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1v-3a3.16 3.16 0 0 0 2-2h1a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1h-1a5 5 0 0 0-2-4V3a4 4 0 0 0-3.2 1.6l-.3.4H11a6 6 0 0 0-6 6v1a5 5 0 0 0 2 4v3a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1z"/><path d="M16 10h.01"/><path d="M2 8v1a2 2 0 0 0 2 2h1"/>',
    "trending-up": '<path d="M16 7h6v6"/><path d="m22 7-8.5 8.5-5-5L2 17"/>',
    "refresh-cw": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
}


def lucide(body, color):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


LOGO = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 80"><defs><linearGradient id="g" x1="0" x2="1">'
        '<stop offset="0" stop-color="#1A73E8"/><stop offset="1" stop-color="#9334E6"/></linearGradient></defs>'
        '<rect x="0" y="0" width="80" height="80" rx="18" fill="url(#g)"/>'
        '<path d="M22 54 L40 22 L58 54 Z" fill="#FFFFFF"/>'
        '<rect x="96" y="22" width="130" height="14" rx="7" fill="#1C1E22"/><rect x="96" y="46" width="90" height="12" rx="6" fill="#80868B"/></svg>')


def bar_chart_svg(values, colors):
    w, h, gap = 360, 200, 16
    bw = (w - gap * (len(values) - 1)) / len(values)
    top = max(values)
    bars = "".join(f'<rect x="{i * (bw + gap):.1f}" y="{h - v / top * h:.1f}" width="{bw:.1f}" height="{v / top * h:.1f}" rx="4" fill="#{colors[i % len(colors)]}"/>'
                   for i, v in enumerate(values))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h + 2}">{bars}<rect x="0" y="{h}" width="{w}" height="2" fill="#DADCE0"/></svg>'


def photo_png():
    im = Image.new("RGB", (1200, 800))
    d = ImageDraw.Draw(im)
    for y in range(800):
        d.line([(0, y), (1200, y)], fill=(26 + y // 8, 115 - y // 12, 232 - y // 6))
    d.ellipse([700, 120, 1000, 420], fill=(249, 171, 0))
    d.polygon([(0, 800), (380, 380), (760, 800)], fill=(15, 80, 60))
    d.polygon([(420, 800), (860, 300), (1200, 800)], fill=(10, 60, 45))
    buf = io.BytesIO(); im.save(buf, "PNG"); buf.seek(0)
    return buf


def build(out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(W), Emu(H)
    apply_theme(prs)
    fit_layouts_16x9(prs)

    # 1. Layout placeholders in theme fonts and colors
    s = prs.slides.add_slide(layout(prs, "Probe Title"))
    s.shapes.title.text = "Fidelity probe: theme, type, vectors"
    s.placeholders[1].text = "Title and subtitle are layout placeholders with no fonts set: they should take Overpass and Inter from the theme."
    notes(s, "Check: title in Overpass, subtitle in Inter; Slides layout menu lists the Probe layouts; theme palette shows the 12 Probe Brand colors.")

    # 2. Type specimen
    s = prs.slides.add_slide(layout(prs, "Probe Blank"))
    text(s, 36, 24, 648, 30, "Type specimen", size=24, font="Overpass", bold=True)
    rows = [("Overpass Bold 36", "Overpass", 36, True), ("Overpass SemiBold 26", "Overpass SemiBold", 26, False),
            ("Inter Regular 18", "Inter", 18, False), ("Verdana 14: the quick brown fox", "Verdana", 14, False),
            ("Nunito 18: the quick brown fox", "Nunito", 18, False), ("Yellowtail 30", "Yellowtail", 30, False),
            ("Brand Sans 18: not a real font, shows the fallback", "Brand Sans", 18, False)]
    y = 70
    for t, f, sz, b in rows:
        text(s, 36, y, 648, sz * 1.35, t, size=sz, font=f, bold=b, name=f"type:{f}:{sz}")
        y += sz * 1.35 + 6
    label(s, "Each line names its font and size. Compare with Format options in Slides.")
    notes(s, "Check: every family survives by name; Overpass SemiBold either maps to Overpass weight 600 or falls back; Brand Sans falls back.")

    # 3. Text controls
    s = prs.slides.add_slide(layout(prs, "Probe Blank"))
    text(s, 36, 24, 648, 30, "Text controls", size=24, font="Overpass", bold=True)
    text(s, 36, 66, 310, 22, "Tracking +3 pt", size=18, font="Inter", spc=3, name="spc:+3")
    text(s, 36, 92, 310, 22, "Tracking −1.5 pt", size=18, font="Inter", spc=-1.5, name="spc:-1.5")
    text(s, 36, 118, 310, 22, [[("ALL CAPS FROM A CAP ATTRIBUTE", {"cap": "all", "spc": 1.2})]], size=12, font="Overpass", bold=True, name="cap:all")
    text(s, 36, 140, 310, 22, [[("E = mc", {}), ("2", {"baseline": 30000}), (" and H", {}), ("2", {"baseline": -25000}), ("O, ", {}),
                                ("bold ", {"bold": True}), ("italic ", {"italic": True}), ("underline ", {"underline": True}),
                                ("accent", {"color": "1A73E8"})]], size=14, font="Inter", name="runs")
    text(s, 36, 168, 310, 70, "Line spacing 0.9. A paragraph long enough to wrap onto a second and third line so the leading shows.",
         size=14, font="Inter", spacing=0.9, name="lnspc:0.9")
    text(s, 36, 240, 310, 90, "Line spacing 1.5. A paragraph long enough to wrap onto a second and third line so the leading shows.",
         size=14, font="Inter", spacing=1.5, name="lnspc:1.5")
    tb = text(s, 370, 66, 314, 110, ["First level bullet", "Second level, en dash", "Third level, chevron", "Back to first"],
              size=14, font="Inter", name="bullets")
    bullets(tb, [0, 1, 2, 0])
    text(s, 370, 190, 150, 60, "Shrink on overflow: this text is far too long for its box and should be scaled down to fit inside it.",
         size=18, font="Inter", autofit="shrink", name="autofit:shrink")
    text(s, 534, 190, 150, 30, "Grow to fit text, then a second line", size=14, font="Inter", autofit="grow", name="autofit:grow")
    text(s, 370, 264, 314, 60, "Anchored bottom, centered", size=14, font="Inter", anchor=MSO_ANCHOR.BOTTOM, align=PP_ALIGN.CENTER, name="anchor:bottom")
    s.shapes[-1].line.color.rgb = rgb("DADCE0")
    label(s, "Tracking, caps, super/subscript, mixed runs, leading, custom bullets, autofit and anchoring.")
    notes(s, "Check: tracking (Format options > Text > letter spacing) at +3 and -1.5 pt; the Slides API can't set it, so PPTX may be the only way in.")

    # 4. Vectors and theme-colored shapes
    s = prs.slides.add_slide(layout(prs, "Probe Blank"))
    text(s, 36, 24, 648, 30, "Vectors and theme colors", size=24, font="Overpass", bold=True)
    counts = {}
    for i, (nm, body) in enumerate(LUCIDE.items()):
        counts[nm] = svg_group(s, lucide(body, "#1A73E8"), 36 + i * 108, 74, 48, 48, f"icon:lucide:{nm}")
        text(s, 36 + i * 108 - 20, 128, 88, 14, nm, size=9, font="Inter", color="5F6368", align=PP_ALIGN.CENTER)
    svg_group(s, LOGO, 36, 170, 240, 80, "logo:gradient")
    for i in range(6):
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(320 + i * 62), Pt(176), Pt(52), Pt(52))
        sh.name = f"theme:accent{i + 1}"
        sh.fill.solid()
        sh.fill.fore_color.theme_color = getattr(MSO_THEME_COLOR, f"ACCENT_{i + 1}")
        sh.line.fill.background()
    ln = s.shapes.add_connector(1, Pt(320), Pt(260), Pt(684), Pt(260))
    ln.line.color.rgb = rgb(INK)
    ln.line.width = Pt(2)
    ln.line._get_or_add_ln().append(etree.fromstring(f'<a:tailEnd xmlns:a="{A}" type="triangle"/>'))
    label(s, "Icons are Lucide strokes outlined by the converter, one group each. Squares are filled with theme accents 1 to 6, not hex.")
    notes(s, "Check: icons are editable shapes (not images); logo keeps its gradient; squares stay linked to the theme (change the theme color in Slides and they follow); arrowhead kept.")

    # 5. Charts
    s = prs.slides.add_slide(layout(prs, "Probe Blank"))
    text(s, 36, 24, 648, 30, "Charts", size=24, font="Overpass", bold=True)
    vals = [42, 68, 55, 91, 77]
    svg_group(s, bar_chart_svg(vals, ["1A73E8"]), 36, 80, 300, 200, "chart:svg-bars")
    for i, (q, v) in enumerate(zip(["Q1", "Q2", "Q3", "Q4", "Q5"], vals)):
        x = 36 + i * (300 / 5)
        text(s, x, 284, 300 / 5 - 8, 14, q, size=10, font="Inter", color="5F6368", align=PP_ALIGN.CENTER, name=f"chart:label:{q}")
        text(s, x, 80 + 200 - v / 91 * 200 - 16, 300 / 5 - 8, 14, str(v), size=10, font="Overpass", bold=True, align=PP_ALIGN.CENTER)
    cd = CategoryChartData()
    cd.categories = ["Q1", "Q2", "Q3", "Q4", "Q5"]
    cd.add_series("Revenue", vals)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Pt(380), Pt(70), Pt(304), Pt(230), cd)
    gf.name = "chart:native"
    label(s, "Left: SVG bars converted to shapes, labels as real text boxes. Right: a native PowerPoint chart.")
    notes(s, "Check: left bars are shapes, labels editable text; right chart becomes a Slides chart, an image, or disappears.")

    # 6. Table, photo, layout with placeholders
    s = prs.slides.add_slide(layout(prs, "Probe Title Only"))
    t = s.shapes.title
    t.text = "Table and photo"
    t.left, t.top, t.width, t.height = Pt(36), Pt(20), Pt(648), Pt(44)
    tbl = s.shapes.add_table(4, 3, Pt(36), Pt(90), Pt(330), Pt(130)).table
    data = [["Plan", "Seats", "Price"], ["Free", "1", "$0"], ["Team", "10", "$90"], ["Org", "100", "$700"]]
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = val
            run = cell.text_frame.paragraphs[0].runs[0]
            run.font.size = Pt(12)
            run.font.name = "Inter"
            run.font.bold = r == 0
            if r == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = rgb("1A73E8")
                run.font.color.rgb = rgb("FFFFFF")
    pic = s.shapes.add_picture(photo_png(), Pt(400), Pt(90), Pt(284), Pt(190))
    pic.crop_left, pic.crop_right, pic.crop_top = 0.1, 0.1, 0.05
    pic.name = "photo:cropped"
    label(s, "Table with a filled header row; a PNG cropped 10% left and right, 5% top. Title is the Title Only layout's placeholder.")
    notes(s, "Check: table stays a Slides table; crop kept; speaker notes (this text) survive.")

    renumber_all(prs)
    prs.save(out)
    return counts


def renumber_all(prs):
    for s in prs.slides:
        renumber(s)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "probe.pptx")
    out.parent.mkdir(parents=True, exist_ok=True)
    counts = build(str(out))
    print(f"✓ {out}  icon paths: {counts}")
