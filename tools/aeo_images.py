#!/usr/bin/env python3
"""Hero and OG images for the Dec 10 answer posts (tools/blog_aeo.py).

Same renderer as workspace_images.py: HTML cards screenshotted with headless Chrome.
Usage: python3 tools/aeo_images.py [name ...]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace_images as W  # noqa: E402

FONT = "font-family:Roboto,Arial,sans-serif"
CARD = "background:#fff;border-radius:14px;box-shadow:0 1px 3px rgba(60,64,67,.3);padding:18px 22px;" + FONT
NAMES = []


def fig(name, product="slides"):
    NAMES.append(name)
    return W.fig(name, product)


def pill(txt, bg, fg="#fff"):
    return f'<span style="display:inline-block;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:500;background:{bg};color:{fg}">{txt}</span>'


YES = pill("Shapes", "#188038")
NO = pill("Picture", "#d93025")
PART = pill("Shapes, with limits", "#8A5A00")


def rows(items, w=600):
    r = "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;gap:16px;padding:11px 0;border-bottom:1px solid #e3e5e8">'
                f'<div><div style="font-size:15px;font-weight:500;color:#1c1e22">{a}</div><div style="font-size:12px;color:#5f6368;margin-top:2px">{b}</div></div>{c}</div>'
                for a, b, c in items)
    return f'<div style="{CARD};width:{w}px">{r}</div>'


@fig("hero-svg-methods")
def hero_methods():
    card = rows([
        ("Export a PNG", "Insert › Image", NO),
        ("EMF, then Google Drawings", "Four steps per file", YES),
        ("PowerPoint, Convert to Shape", "Desktop PowerPoint, then a .pptx", YES),
        ("Insert SVG extension", "One editable SVG a day on the free tier", YES),
        ("SVG to Slides", "Extension, web uploader, add-on, Figma plugin", YES),
    ])
    return W.hero("slides", "Every way to get an SVG into Slides", card, foot="What each route lands as")


@fig("hero-slides-shapes")
def hero_shapes():
    ok = '<b style="color:#188038">Yes</b>'
    part = '<b style="color:#8A5A00">Partly</b>'
    no = '<b style="color:#d93025">No</b>'
    items = [("Edit points", "Polylines only", part), ("Mask an image to a shape", "Preset shapes, from Crop", part),
             ("Eyedropper and RGBA colors", "Since February 2023", ok), ("Gradient fills", "Fill color › Gradient", ok),
             ("Layers panel", "Arrange › Order instead", no), ("Merge or subtract shapes", "No command", no),
             ("Import an SVG as shapes", "No SVG import", no)]
    card = rows(items, 620)
    return W.hero("slides", "What Slides can and can&rsquo;t do with shapes", card, foot="December 2026")


@fig("hero-ext-addon")
def hero_ext():
    def col(title, sub, lines, hl):
        li = "".join(f'<div style="font-size:13px;padding:6px 0;border-top:1px solid #eceef1;color:#1c1e22">{x}</div>' for x in lines)
        border = "border:2.5px solid var(--pcd)" if hl else "border:1px solid #dadce0"
        return (f'<div style="{CARD};width:290px;{border}"><div style="font:800 20px Overpass,sans-serif;color:#1c1e22">{title}</div>'
                f'<div style="font-size:12px;color:#5f6368;margin:2px 0 10px">{sub}</div>{li}</div>')
    a = col("Chrome extension", "Runs in the Slides page", ["Content scripts in the editor tab", "Hands shapes over like a paste", "No Google account permission", "Any shape it can describe"], True)
    b = col("Editor add-on", "Runs as Apps Script", ["Dialog or 300 px sidebar", "Edits through the Slides service", "Asks for access to the file", "Preset shapes, text, images"], False)
    return W.hero("slides", "Can a Chrome extension edit Google Slides?", f'<div style="display:flex;gap:18px">{a}{b}</div>', foot="Extensions vs add-ons")


@fig("hero-ppt-slides")
def hero_ppt():
    def r(a, b):
        return (f'<div style="display:grid;grid-template-columns:230px 30px 1fr;align-items:center;padding:10px 0;border-bottom:1px solid #e3e5e8">'
                f'<div style="font-size:14px;font-weight:500">{a}</div><div style="color:#9aa0a6;font-size:18px">&rarr;</div><div style="font-size:14px;color:#1c1e22">{b}</div></div>')
    head = ('<div style="display:grid;grid-template-columns:230px 30px 1fr;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#5f6368;padding-bottom:6px">'
            '<div>PowerPoint</div><div></div><div>Google Slides</div></div>')
    body = "".join(r(a, b) for a, b in [("Merge Shapes", "No built-in command"), ("Edit Points", "Polylines only"), ("Selection Pane", "Arrange › Order"),
                                        ("Convert to Shape (SVG)", "No SVG import"), ("Crop to Shape", "Mask, from the Crop menu"), ("Format Painter", "Paint format")])
    return W.hero("slides", "Where PowerPoint&rsquo;s shape tools went", f'<div style="{CARD};width:640px">{head}{body}</div>', foot="Shape tools, mapped")


@fig("hero-svg-trouble")
def hero_trouble():
    code = [("&lt;svg viewBox=\"0 0 24 24\" <mark>stroke=\"currentColor\"</mark>&gt;", True),
            ("  &lt;style&gt;<mark>.a{fill:#0b57d0}</mark>&lt;/style&gt;", True),
            ("  &lt;path class=\"a\" d=\"M4 4h16v16H4z\"/&gt;", False),
            ("  <mark>&lt;text</mark> x=\"4\" y=\"14\"&gt;Q4&lt;/text&gt;", True),
            ("  <mark>&lt;filter</mark> id=\"s\"&gt;&hellip;&lt;/filter&gt;", True),
            ("&lt;/svg&gt;", False)]
    lines = "".join(f'<div style="padding:3px 0">{c}</div>' for c, _ in code)
    card = (f'<div style="background:#1c1e22;color:#e8eaed;border-radius:14px;padding:22px 26px;width:600px;font:15px \'Roboto Mono\',monospace;line-height:1.6">'
            f'<style>mark{{background:var(--pc);color:#1c1e22;border-radius:3px;padding:0 3px}}</style>{lines}</div>')
    return W.hero("slides", "Why your SVG won&rsquo;t go into Slides", card, foot="Symptom by symptom")


@fig("hero-text-spacing")
def hero_spacing():
    def sample(label, html, note):
        return (f'<div style="padding:12px 0;border-bottom:1px solid #e3e5e8;display:grid;grid-template-columns:150px 1fr;align-items:center">'
                f'<div><div style="font-size:14px;font-weight:500">{label}</div><div style="font-size:11.5px;color:#5f6368">{note}</div></div>{html}</div>')
    ov = "font:800 30px Overpass,sans-serif;color:#1c1e22"
    card = (f'<div style="{CARD};width:640px">'
            + sample("Letter spacing", f'<div style="{ov};letter-spacing:6px">LAUNCH</div>', "Tracking, in points")
            + sample("Kerning", f'<div style="{ov}">AV To <span style="font-size:13px;font-weight:400;color:#5f6368;font-family:Roboto">set by the font</span></div>', "No control")
            + sample("Line spacing", '<div style="font:500 14px/1.0 Roboto;color:#1c1e22">Two lines set tight,<br>at a custom 1.0</div>', "Leading, a multiple")
            + sample("Paragraph spacing", '<div style="font:500 14px Roboto;color:#1c1e22">First paragraph<div style="height:12px"></div>Second, 12 pt after</div>', "Before and after, in points")
            + "</div>")
    return W.hero("slides", "Text spacing in Google Slides", card, foot="Four controls, one you can&rsquo;t set")


# ====================================================================== Dec 15-19 posts (tools/blog_dec19.py)
@fig("hero-rmbg")
def hero_rmbg():
    chk = ('background-image:linear-gradient(45deg,#e3e5e8 25%,transparent 25%),linear-gradient(-45deg,#e3e5e8 25%,transparent 25%),'
           'linear-gradient(45deg,transparent 75%,#e3e5e8 75%),linear-gradient(-45deg,transparent 75%,#e3e5e8 75%);'
           'background-size:16px 16px;background-position:0 0,0 8px,8px -8px,-8px 0')
    prod = ('<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-46%);width:92px;height:62px;border-radius:8px;background:#1c1e22">'
            '<div style="position:absolute;left:8px;top:7px;right:8px;bottom:12px;border-radius:3px;background:#3B5BDB"></div></div>'
            '<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,170%);width:118px;height:8px;border-radius:2px;background:#5f6368"></div>')
    def tile(label, sub, bg, inner, pillhtml):
        return (f'<div style="{CARD};width:200px;padding:14px"><div style="position:relative;height:130px;border-radius:8px;overflow:hidden;{bg}">{inner}</div>'
                f'<div style="font-size:14px;font-weight:500;margin-top:10px;color:#1c1e22">{label}</div>'
                f'<div style="font-size:12px;color:#5f6368;margin:2px 0 8px">{sub}</div>{pillhtml}</div>')
    logo = ('<svg viewBox="0 0 120 80" style="position:absolute;left:40px;top:25px;width:120px;height:80px">'
            '<circle cx="30" cy="40" r="22" fill="#F4B400"/><rect x="60" y="22" width="44" height="36" rx="8" fill="#1c1e22"/></svg>')
    a = tile("Photo on white", "As delivered", "background:#fff;border:1px solid #dadce0", prod, NO)
    b = tile("Remove background", "Edit image &rsaquo; Remove background", chk, prod, NO)
    c = tile("Logo as SVG", "Converted to shapes", "background:#1c1e22", logo, YES)
    card = f'<div style="display:flex;gap:16px">{a}{b}{c}</div>'
    return W.hero("slides", "Remove an image background in Slides", card, foot="Cut out photos, convert logos")


@fig("hero-drive-html", "drive")
def hero_drive_html():
    ok = '<b style="color:#188038">Loaded</b>'
    no = '<b style="color:#d93025">Didn&rsquo;t load</b>'
    items = [("Inline &lt;svg&gt;", "Inside the file", ok), ("Data-URI image", "Inside the file", ok),
             ("Script and localStorage", "Slider and running total", ok),
             ("Image by full URL", "From another site", no), ("Image in the same folder", "Relative path", no),
             ("fetch() to another site", "Live data", no)]
    card = rows(items, 600)
    return W.hero("drive", "What Drive&rsquo;s HTML preview loads", card, foot="Tested Dec 19, 2026")


@fig("hero-vids-doc", "vids")
def hero_vids_doc():
    doc = ('<div style="width:170px;height:220px;background:#fff;box-shadow:0 1px 3px rgba(60,64,67,.3);border-radius:4px;padding:16px;box-sizing:border-box">'
           '<div style="font:800 15px Overpass,sans-serif;color:#1c1e22;line-height:1.1">Launch one-pager</div>'
           + "".join(f'<div style="height:6px;margin-top:9px;background:#e3e5e8;border-radius:2px;width:{w}%"></div>' for w in (100, 92, 96, 70))
           + '<div style="height:52px;margin-top:12px;background:#E6EBFC;border-radius:4px"></div>'
           + "".join(f'<div style="height:6px;margin-top:9px;background:#e3e5e8;border-radius:2px;width:{w}%"></div>' for w in (100, 84))
           + '</div>')
    def opt(k, v):
        return (f'<div style="display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid #e3e5e8;font-size:13.5px">'
                f'<span style="color:#5f6368">{k}</span><b style="color:#1c1e22;font-weight:500">{v}</b></div>')
    panel = (f'<div style="{CARD};width:330px">'
             '<div style="font:800 16px Overpass,sans-serif;color:#1c1e22;margin-bottom:6px">Make a video</div>'
             + opt("Type", "Document text as script") + opt("Length", "1 minute") + opt("Style", "Your reference image")
             + opt("Images", "From the document") + '</div>')
    arrow = '<div style="font-size:34px;color:#fff">&rarr;</div>'
    card = f'<div style="display:flex;align-items:center;gap:22px">{doc}{arrow}{panel}</div>'
    return W.hero("vids", "From one-pager to pitch video", card, foot="Google Vids, December 2026")


if __name__ == "__main__":
    W.main(set(sys.argv[1:]) or set(NAMES))
