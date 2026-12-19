"""/vector-editor: the editing toolkit on one page.

The homepage sells SVG import. This page is the second way in, for people who
want to draw, reshape, combine, mask or recolor in Google Slides and have never
searched for an SVG converter. Each section is a short description, one clip
already used on /whats-new, the keys, and links to the docs topic and the guide.

Every statement comes from the docs topics it links to (docs_guide.py) or from
/whats-new. Don't add a claim that isn't backed by one of those.
"""
import product as PR
import site_content as C
import site_pages as P

TITLE = "Vector Editor for Google Slides: Points, Pen, Masks | SVG to Slides"
DESC = ("Edit points and curves, draw with a pen, combine shapes, mask images, outline text, manage layers and "
        "replace colors across a deck, all inside Google Slides. Free Chrome extension.")

# (anchor, heading, paragraph, clip, keys [(label, mac keys)], docs slug, guide slug or None)
# clip: ("lot", lottie name, aria label, caption) or ("vid", file stem, aria label, caption)
TOOLS = [
    ("points", "Edit points and curves",
     "Double-click any shape and click <b>Edit Shape</b>. A vector editor opens on the slide at the shape&rsquo;s exact "
     "size and position. Drag points and curve handles, add or remove points, scale, rotate or skew with the box, or type "
     "exact sizes. Click <b>Done</b> and the shape updates in place. Slides&rsquo; own Edit points works only on "
     "polylines, which have straight segments only.",
     ("vid", "edit-points", "Double-clicking a palm tree in Google Slides and dragging its points and curve handles in the editor",
      "Double-click, Edit Shape, drag."),
     [("Add or remove a point", "<kbd>P</kbd>, then click"), ("Smooth or corner point", "Double-click the point"),
      ("Apply", "<kbd>&#8629;</kbd> or Done")],
     "edit-shape", "edit-points-google-slides"),
    ("corners", "Round any corner",
     "In Edit Shape, shapes with corners show a small circle inside each corner. Drag it toward the middle, or type a "
     "radius in pixels. Select several shapes to give them all the same radius.",
     ("vid", "round-corners", "Selecting three cards, dragging a corner handle to round all twelve corners, then typing 25",
      "Three cards, twelve corners, one drag. Then type 25."),
     [("Radius in 10 px steps", "Hold <kbd>&#8679;</kbd> while dragging")],
     "round-corners", None),
    ("pen", "Draw with the pen",
     "The pen draws new shapes point by point, anywhere on the slide. Click for a corner, drag for a curve, and click the "
     "first point to close the shape. With snapping on, points and handles land on a grid.",
     ("lot", "13_pen", "Drawing a curved wave shape with the pen while points and handles snap to a 20 pixel grid",
      "Click for corners, drag for curves. Every point and handle lands on the grid."),
     [("Pen", "<kbd>&#8997;&#8679;P</kbd>"), ("Keep to 45&deg;", "Hold <kbd>&#8679;</kbd>"), ("Leave the path open", "<kbd>&#8629;</kbd> or <kbd>Esc</kbd>")],
     "pen", "pen-tool-google-slides"),
    ("combine", "Union, subtract, intersect, exclude",
     "Select two or more shapes and make one shape from them. Union covers everything, Subtract cuts the shapes above "
     "out of the bottom one, Intersect keeps the overlap, Exclude keeps everything but the overlap. Each is one undo step.",
     ("lot", "13_combine", "Four shapes combined into one cloud with Union, then undone and redone in one press each",
      "Union, then &#8984;Z and &#8679;&#8984;Z."),
     [("Union", "<kbd>&#8997;&#8679;U</kbd>"), ("Subtract", "<kbd>&#8997;&#8679;S</kbd>"),
      ("Intersect", "<kbd>&#8997;&#8679;I</kbd>"), ("Exclude", "<kbd>&#8997;&#8679;E</kbd>")],
     "combine-shapes", "combine-shapes-google-slides"),
    ("mask", "Mask an image with any shape",
     "Put a shape over a picture, select both, and mask. Any shape or group of shapes can be the mask, not just the crop "
     "shapes in Slides&rsquo; menu. The shape stays on top as an outline. Double-click the result to move or resize the "
     "picture under it.",
     ("lot", "14_mask", "Double-clicking a photo masked by an arch, dragging and resizing the whole picture under it, then confirming",
      "Double-click, drag the picture, resize it, confirm."),
     [("Mask image with shape", "<kbd>&#8997;&#8679;K</kbd>"), ("Adjust the picture", "Double-click the group")],
     "mask-image", None),
    ("outline", "Turn strokes and text into shapes",
     "<b>Turn stroke into shape</b> makes lines and borders into filled shapes. <b>Turn text into shapes</b> makes text into shapes whose "
     "points you can edit, or use as a mask. On the computer that outlined it, the same command puts the text back.",
     ("lot", "13_beach", "Typing BEACH in a heavy condensed font, outlining it, and masking a beach photo with the letters",
      "Type, outline, select both, mask."),
     [("Turn text into shapes", "<kbd>&#8997;&#8984;T</kbd>")],
     "outline-stroke-text", None),
    ("color", "Color, gradients and Replace a color",
     "The paint bucket opens a color panel with opacity, an eyedropper and a gradient builder, for the fill or the stroke. "
     "With words highlighted it sets their color. With nothing selected it becomes <b>Replace a color</b>: pick a color "
     "in use and choose what it becomes, on one slide or every slide. The slide shows each change while you pick.",
     ("lot", "14_replace", "Picking a teal in Replace a color, choosing indigo, ticking All slides, then every slide in the deck changing in turn",
      "Pick the color, choose the new one, tick All slides."),
     [("Fill color, or Replace a color", "<kbd>&#8997;&#8679;F</kbd>"), ("Stroke color", "<kbd>&#8997;&#8679;L</kbd>")],
     "fill-stroke", "replace-color-google-slides"),
    ("layers", "Layers",
     "List every object on the slide, front first. Click a row to select it, drag rows to restack, double-click to rename, "
     "and hide an object while you work. Nested groups open in the list.",
     ("lot", "13_layers", "Opening three levels of nested groups in the Layers panel, Command-clicking an icon on the slide, and renaming it",
      "Three levels down, Command-click, rename."),
     [("Layers", "<kbd>&#8997;1</kbd>")],
     "layers", None),
    ("palette", "Find a tool",
     "A searchable list of every command with its shortcut. Type a few letters, move with the arrow keys and press Enter.",
     ("lot", "13_palette", "Opening the command palette, scrolling through every command group, and searching for mask",
      "&#8984;\\, type, Enter."),
     [("Find a tool", "<kbd>&#8984;\\</kbd>"), ("Open the toolbar", "<kbd>&#8997;\\</kbd>")],
     "command-palette", None),
]

GUIDES = [s for *_x, s in TOOLS if s]


def _clip(c):
    kind, name, label, cap = c
    if kind == "vid":
        media = (f'<video src="/static/whats-new/{name}.mp4" poster="/static/whats-new/{name}.jpg" autoplay muted loop '
                 f'playsinline preload="metadata" aria-label="{label}"></video>')
    else:
        ratio = "2080/1440" if name == "recolor" else "16/9"
        media = f'<div class="lot" data-lottie="/static/lottie/svgslides_{name}.json" style="aspect-ratio:{ratio}" role="img" aria-label="{label}"></div>'
    return f'<div class="clip">{media}</div><p class="cap">{cap}</p>'


def _guide_nav(slug):
    return next(p["nav"] for p in C.PAGES if p["slug"] == slug)


def vector_editor_page(ctx):
    cws = P.cws
    jump = "".join(f'<li><a href="#{a}">{h}</a></li>' for a, h, *_r in TOOLS)
    secs = []
    for a, h, para, clip, keys, docs, guide in TOOLS:
        krows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in keys)
        more = f'<a href="/docs/{docs}">Full reference</a>'
        if guide:
            more = f'<a href="/guides/{guide}">{_guide_nav(guide)}</a> &middot; ' + more
        secs.append(f'''    <h2 id="{a}">{h}</h2>
    <p>{para}</p>
    {_clip(clip)}
    <table><tbody>{krows}</tbody></table>
    <p class="more">{more}</p>''')
    body = f"""  <div class="wrap"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; Vector editor</p></div>
  <section class="wrap phero wnp">
    <h1>A vector editor inside Google Slides&trade;.</h1>
    <p class="lede">SVG to Slides adds the drawing tools Slides leaves out: point editing, a pen, shape combining, image masks, outline text, layers, and a color panel with gradients. They work on any shape in the deck, including Slides&rsquo; own shapes, not only SVGs you bring in.</p>
    <div class="ctas"><a class="btn btn-primary" href="{cws('vector-editor', 'hero')}" data-cta="hero"><img src="/static/chrome-glyph.svg" alt="">Add to Chrome, free</a><a class="btn btn-ghost" href="/docs/toolbar">Read the docs</a></div>
    <p class="free">{C.FREE_LINE}</p>
  </section>
  <article class="about wn">
    <h2 id="contents">The tools</h2>
    <ul class="jump">{jump}</ul>
{chr(10).join(secs)}
    <h2 id="any-shape">Works on any shape</h2>
    <p>The tools open on shapes from Slides&rsquo; shape menu, arrows, lines, text boxes and WordArt as well as on SVGs. The extension converts the object into custom shapes first and says what that costs before you start, for example &ldquo;text becomes outlines&rdquo;. <a href="/docs/convert-slides-shapes">What each object becomes</a>.</p>
    <p>Combine, mask, color changes and a whole Edit Shape session each undo with one press of &#8984;Z. On Windows, use Ctrl for &#8984; and Alt for &#8997;.</p>
    <h2 id="where">Where it runs</h2>
    <p>The editing tools are in the Chrome extension, version {PR.VERSION}. It asks Chrome for {PR.PERMISSIONS} Files are converted inside your browser, and nothing is uploaded. The <a href="/convert">web uploader</a> and the <a href="/google-slides-addon">add-on</a> insert SVGs but have no editing tools.</p>
  </article>
  <div class="wrap"><hr class="rule" style="margin-top:56px"></div>
  <section class="wrap close">
    <h2>Draw in Google Slides&trade;.</h2>
    <div class="ctas"><a class="btn btn-primary" href="{cws('vector-editor', 'close')}" data-cta="close"><img src="/static/chrome-glyph.svg" alt="">Add to Chrome, free</a><a class="btn btn-ghost" href="/whats-new">What&rsquo;s new in {PR.minor()}</a></div>
  </section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": "Vector editor for Google Slides", "url": C.SITE + "/vector-editor",
           "description": DESC, "about": {"@id": C.SITE + "/#app"}},
          ctx["crumbs"]([("Vector editor", "/vector-editor")])]
    css = ".jump{columns:2;column-gap:28px}.wn .more{font-size:15px;margin:-.4em 0 2em}.wn .more a{color:var(--blue-ink,#0b57d0)}@media (max-width:560px){.jump{columns:1}}"
    doc = P.shell(title=TITLE, desc=DESC, path="/vector-editor", body=body, md="/vector-editor.md",
                  extra_css=P.ABOUT_CSS + P.WHATS_NEW_CSS + css, campaign="vector-editor",
                  ld_block=ctx["ld_block"](ld), tail=ctx["lottie_js"], **ctx["common"])
    import re
    strip = lambda s: re.sub(r"<[^>]+>", "", s).replace("&rsquo;", "'").replace("&ldquo;", '"').replace("&rdquo;", '"') \
        .replace("&#8997;", "Option+").replace("&#8679;", "Shift+").replace("&#8984;", "Command+").replace("&#8629;", "Enter") \
        .replace("&deg;", "°").replace("&middot;", "·").replace("&trade;", "™")
    md = [f"# A vector editor inside Google Slides", "",
          "SVG to Slides adds the drawing tools Slides leaves out: point editing, a pen, shape combining, image masks, outline text, "
          "layers, and a color panel with gradients. They work on any shape in the deck, not only SVGs you bring in.", "",
          f"_{C.FREE_LINE}_ Install: {C.CWS}", ""]
    for a, h, para, clip, keys, docs, guide in TOOLS:
        md += [f"## {h}", strip(para), ""] + [f"- {strip(k)}: {strip(v)}" for k, v in keys]
        md += [f"- Reference: {C.SITE}/docs/{docs}.md"] + ([f"- Guide: {C.SITE}/guides/{guide}.md"] if guide else []) + [""]
    md += ["## Where it runs",
           f"Chrome extension {PR.VERSION}, on Google Slides pages only. Chrome permissions: {PR.PERMISSIONS} "
           "Files are converted inside the browser; nothing is uploaded. The web uploader and the add-on insert SVGs but have no editing tools.", ""]
    return doc, "\n".join(md)


# ---------------------------------------------------------------------------
# /teachers: the same tools, framed as classroom tasks, plus a section a
# teacher can forward to school IT. The IT facts come from /privacy and the
# docs topic permissions-privacy; product.py supplies version and permissions.
# Keep both in step with /privacy when the extension's storage or network use
# changes.

T_TITLE = "SVG to Slides for Teachers: Clipart, Shapes and Photos in Google Slides"
T_DESC = ("Recolor clipart to your class colors, make shapes the menu doesn't have, put photos in any shape, and "
          "change a color across a whole template in Google Slides. Free Chrome extension. Nothing is uploaded.")
CWS_ID = C.CWS.rsplit("/", 1)[1]

T_TASKS = [
    ("clipart", "Recolor clipart to your class colors",
     "Clipart often comes as an SVG file. Drag the .svg onto a slide and every part arrives as its own Slides shape. "
     "Select one piece, recolor it with the regular fill picker, and resize it without losing quality.",
     ("lot", "recolor", "Selecting one part of an imported SVG in Google Slides and recoloring it with the fill picker",
      "Select one part, recolor it with the fill picker."),
     "Check your clipart&rsquo;s terms first: some artists allow editable or moveable pieces only with an extended license.",
     [("/guides/recolor-svg-in-google-slides", "Recoloring SVGs in Google Slides"),
      ("/guides/insert-svg-into-google-slides", "Inserting an SVG, step by step")]),
    ("shapes", "Make the shapes the menu doesn&rsquo;t have",
     "Draw a shape point by point with the pen, or build one from shapes you already have: Union joins them, "
     "Subtract cuts one out of another. To reshape anything later, double-click it and click <b>Edit Shape</b>.",
     ("lot", "13_pen", "Drawing a curved wave shape with the pen while points and handles snap to a grid",
      "Click for corners, drag for curves."),
     None,
     [("/guides/pen-tool-google-slides", "Pen tool for Google Slides"),
      ("/guides/combine-shapes-google-slides", "Combine shapes in Google Slides"),
      ("/guides/edit-points-google-slides", "Edit points in Google Slides")]),
    ("photos", "Put a photo in any shape",
     "Put a shape over a picture, select both, and mask. Any shape or group of shapes can be the mask, including "
     "letters you have outlined, so a student photo can sit inside a star or the first letter of their name. "
     "Double-click the result to move the photo under the shape.",
     ("lot", "13_beach", "Typing BEACH in a heavy font, outlining it, and masking a beach photo with the letters",
      "Type, outline, select both, mask."),
     None,
     [("/docs/mask-image", "Masking an image with a shape"), ("/docs/outline-stroke-text", "Outlining text")]),
    ("templates", "Change one color across a whole template",
     "With nothing selected, open <b>Replace a color</b>, pick the color to change and the new one, and tick "
     "<b>All slides</b>. Fills, strokes, gradient stops and text change, inside groups too, and one &#8984;Z undoes the lot.",
     ("lot", "14_replace", "Replacing a teal with indigo across every slide of a Google Slides deck",
      "Pick the color, choose the new one, tick All slides."),
     None,
     [("/guides/replace-color-google-slides", "Replace a color across Google Slides")]),
]


def _it_rows():
    return [
        ("Google account access", "None. The extension asks for no Google sign-in and no Google permission. It cannot read "
                                  "Drive or reach presentations through Google&rsquo;s API."),
        ("Chrome permissions", f"Version {PR.VERSION}: {PR.PERMISSIONS}"),
        ("Files", "Converted inside the browser. Nothing is uploaded."),
        ("Network", "Turn text into shapes downloads its font from Google Fonts, and the icon finder (1.4.3) sends your search words to svgslid.es without cookies. The request names the font "
                    "family, weight and style, is sent without cookies, and carries no text, files or slide content."),
        ("Stored on the computer", "Whether the toolbar and Layers are open, snapping settings, layer names, recent colors, "
                                   "the original text of text turned into shapes, the original outline of shapes whose stroke was moved, "
                                   "and whether the update note was shown. Not synced. Removed with the extension."),
        ("Tracking", "None in the extension. No account."),
        ("Chrome Web Store ID", f"<code>{CWS_ID}</code>, for an allowlist or force-install in the Google Admin console."),
    ]


def teachers_page(ctx):
    cws = P.cws
    secs = []
    for a, h, para, clip, note, links in T_TASKS:
        more = " &middot; ".join(f'<a href="{u}">{t}</a>' for u, t in links)
        secs.append(f"""    <h2 id="{a}">{h}</h2>
    <p>{para}</p>
    {_clip(clip)}""" + (f"\n    <p>{note}</p>" if note else "") + f"""
    <p class="more">{more}</p>""")
    it = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in _it_rows())
    body = f"""  <div class="wrap"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; For teachers</p></div>
  <section class="wrap phero wnp">
    <h1>Classroom visuals, made in Google Slides&trade;.</h1>
    <p class="lede">Recolor clipart to match your room, make the shapes the menu doesn&rsquo;t have, put a student photo in any shape, and change one color across a whole template. SVG to Slides is a free Chrome extension. It converts files inside your browser, and nothing is uploaded.</p>
    <div class="ctas"><a class="btn btn-primary" href="{cws('teachers', 'hero')}" data-cta="hero"><img src="/static/chrome-glyph.svg" alt="">Add to Chrome, free</a><a class="btn btn-ghost" href="#it">For your IT team</a></div>
    <p class="free">{C.FREE_LINE}</p>
  </section>
  <article class="about wn">
{chr(10).join(secs)}
    <h2 id="it">For your school&rsquo;s IT team</h2>
    <p>If your school limits Chrome extensions, send this section to whoever approves them. Where your school allows requests, you can also click <b>Request</b> on the extension&rsquo;s Chrome Web Store page.</p>
    <table><tbody>{it}</tbody></table>
    <p>The <a href="/convert">web uploader</a> and the <a href="/google-slides-addon">Workspace add-on</a> work differently: they send files to the svgslid.es server to convert. The extension is the one that uploads nothing.</p>
    <p class="more"><a href="/privacy">Privacy policy</a> &middot; <a href="/docs/permissions-privacy">Permissions by version</a> &middot; <a href="/specs">Specs</a></p>
  </article>
  <div class="wrap"><hr class="rule" style="margin-top:56px"></div>
  <section class="wrap close">
    <h2>Use it in your next lesson.</h2>
    <div class="ctas"><a class="btn btn-primary" href="{cws('teachers', 'close')}" data-cta="close"><img src="/static/chrome-glyph.svg" alt="">Add to Chrome, free</a><a class="btn btn-ghost" href="/vector-editor">Every editing tool</a></div>
  </section>"""
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": "SVG to Slides for teachers",
           "url": C.SITE + "/teachers", "description": T_DESC, "about": {"@id": C.SITE + "/#app"},
           "audience": {"@type": "EducationalAudience", "educationalRole": "teacher"}},
          ctx["crumbs"]([("For teachers", "/teachers")])]
    css = ".wn .more{font-size:15px;margin:-.4em 0 2em}.wn .more a{color:var(--blue-ink,#0b57d0)}.wn td:first-child{white-space:nowrap;vertical-align:top;font-weight:600}.wn code{font-size:13px;word-break:break-all}@media (max-width:560px){.wn td:first-child{white-space:normal;width:36%}}"
    doc = P.shell(title=T_TITLE, desc=T_DESC, path="/teachers", body=body, md="/teachers.md",
                  extra_css=P.ABOUT_CSS + P.WHATS_NEW_CSS + css, campaign="teachers",
                  ld_block=ctx["ld_block"](ld), tail=ctx["lottie_js"], **ctx["common"])
    import re
    strip = lambda s: re.sub(r"<[^>]+>", "", s).replace("&rsquo;", "'").replace("&#8984;", "Command+").replace("&middot;", "·").replace("&trade;", "™")
    md = ["# Classroom visuals, made in Google Slides", "",
          "Recolor clipart to match your room, make the shapes the menu doesn't have, put a student photo in any shape, and "
          "change one color across a whole template. SVG to Slides is a free Chrome extension. It converts files inside "
          "your browser, and nothing is uploaded.", "", f"_{C.FREE_LINE}_ Install: {C.CWS}", ""]
    for a, h, para, clip, note, links in T_TASKS:
        md += [f"## {strip(h)}", strip(para)] + ([strip(note)] if note else []) + [""] + [f"- {strip(t)}: {C.SITE}{u}" for u, t in links] + [""]
    md += ["## For your school's IT team", ""] + [f"- {strip(k)}: {strip(v)}" for k, v in _it_rows()]
    md += ["", "The web uploader and the Workspace add-on send files to the svgslid.es server to convert. The extension uploads nothing.",
           f"Privacy policy: {C.SITE}/privacy · Permissions by version: {C.SITE}/docs/permissions-privacy.md", ""]
    return doc, "\n".join(md)
