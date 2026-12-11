"""/devlog: working notes on building SVG to Slides, newest first.

Linked from the footer only (About column), not from the nav.

Entries are data (ENTRIES below). Each entry has an id (its anchor), a date,
a local time when one is known (America/New_York), a title, an optional
release tag, and a list of blocks. Prose blocks take a little markup:
`code`, [label](url), and plain HTML entities. Commit chips come from
tools/devlog_data.py, which is generated from git; regenerate it when an
entry links a commit that isn't there yet.

Every fact in here comes from the repo (commits, messages, code), the
project notes, or files in the working folder. DevTools panels are drawn in
HTML from DOM captured in a live Slides editor tab, so they show real
element names, classes and attribute values.
"""
import datetime as dt
import html
import re

import site_content as C
from devlog_data import COMMITS, DAYS

REPO = "https://github.com/joegelman/svg-to-g-slides"
GH = lambda h: f"{REPO}/commit/{COMMITS[h][0]}"


# ------------------------------------------------------------------ inline
def inline(s):
    """`code` -> <code>, [x](url) -> link. Everything else is trusted HTML."""
    parts = re.split(r"(`[^`]+`)", s)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f"<code>{html.escape(p[1:-1], quote=False)}</code>")
        else:
            out.append(re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', p))
    return "".join(out)


def plain(s):
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s)


# ------------------------------------------------------------------ blocks
def P(s):
    return ("p", s)


def UL(*items):
    return ("ul", items)


def CODE(label, src, diff=False, lang=None):
    return ("code", label, src.strip("\n"), diff)


def FIG(src, alt, cap, w=None, h=None, webp=None):
    return ("fig", src, alt, cap, w, h, webp)


def VIDEO(src, poster, alt, cap):
    return ("video", src, poster, alt, cap)


def RAW(h, md=""):
    return ("raw", h, md)


def COMMITS_(*hs):
    return ("commits", hs)


def render_code(label, src, diff):
    rows = []
    for line in src.split("\n"):
        e = html.escape(line, quote=False) or " "
        cls = ""
        if diff and line.startswith("+"):
            cls = "add"
        elif diff and line.startswith("-"):
            cls = "del"
        elif re.match(r"\s*(//|#(?!!)|--\s)", line):
            cls = "co"
        rows.append(f'<span class="{cls}">{e}</span>' if cls else e)
    return (f'<figure class="dl-code"><figcaption>{inline(label)}</figcaption>'
            f'<pre><code>{chr(10).join(rows)}</code></pre></figure>')


def render_block(b):
    k = b[0]
    if k == "p":
        return f"<p>{inline(b[1])}</p>"
    if k == "ul":
        return "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in b[1]) + "</ul>"
    if k == "code":
        return render_code(b[1], b[2], b[3])
    if k == "fig":
        _, src, alt, cap, w, h, webp = b
        dims = f' width="{w}" height="{h}"' if w else ""
        img = f'<img src="{src}" alt="{html.escape(alt)}"{dims} loading="lazy" decoding="async">'
        if webp:
            img = f'<picture><source srcset="{webp}" type="image/webp">{img}</picture>'
        return f'<figure class="dl-fig">{img}<figcaption>{inline(cap)}</figcaption></figure>'
    if k == "video":
        _, src, poster, alt, cap = b
        return (f'<figure class="dl-fig"><video src="{src}" poster="{poster}" muted playsinline loop controls preload="none" '
                f'aria-label="{html.escape(alt)}"></video><figcaption>{inline(cap)}</figcaption></figure>')
    if k == "raw":
        return b[1]
    if k == "commits":
        chips = "".join(
            f'<a class="ck" href="{GH(h)}" title="{html.escape(COMMITS[h][1])} ({COMMITS[h][2]})">'
            f'<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="3" fill="none" stroke="currentColor" stroke-width="1.6"/>'
            f'<path d="M0 8h5M11 8h5" stroke="currentColor" stroke-width="1.6"/></svg>{h}</a>' for h in b[1])
        return f'<p class="dl-commits">{chips}</p>'
    raise ValueError(k)


def block_md(b):
    k = b[0]
    if k == "p":
        return plain_md(b[1])
    if k == "ul":
        return "\n".join(f"- {plain_md(i)}" for i in b[1])
    if k == "code":
        return f"{plain(b[1])}:\n\n```\n{b[2]}\n```"
    if k in ("fig", "video"):
        cap = b[3] if k == "fig" else b[4]
        return f"Figure: {plain(cap)}"
    if k == "raw":
        return b[2]
    if k == "commits":
        return "Commits: " + ", ".join(f"[{h}]({GH(h)})" for h in b[1])
    return ""


def plain_md(s):
    s = re.sub(r"\[([^\]]+)\]\((#[^)]+)\)", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\(/([^)]*)\)", lambda m: f"[{m.group(1)}]({C.SITE}/{m.group(2)})", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s)


# ------------------------------------------------------------ diagrams
def flow(*nodes, note=None):
    """nodes: (title, sub, kind) with kind in '', 'ok', 'bad', 'key'."""
    out = []
    for i, n in enumerate(nodes):
        t, sub, kind = (list(n) + ["", ""])[:3]
        if i and kind not in ("okb", "badb"):
            out.append('<span class="fa" aria-hidden="true">&rarr;</span>')
        out.append(f'<span class="fn {kind}"><b>{inline(t)}</b>' + (f"<small>{inline(sub)}</small>" if sub else "") + "</span>")
    n = f'<p class="fnote">{inline(note)}</p>' if note else ""
    return f'<div class="flow">{"".join(out)}</div>{n}'


def flows(cap, *rows):
    body = "".join(f'<div class="frow"><span class="flab">{inline(lab)}</span>{f}</div>' for lab, f in rows)
    return RAW(f'<figure class="dl-flows">{body}<figcaption>{inline(cap)}</figcaption></figure>',
               "Diagram: " + plain(cap))


# ---------------------------------------------------- DevTools panels
DT_TABS = ["Elements", "Console", "Sources", "Network", "Performance", "Memory", "Application"]
DT_ICONS = ('<span class="dt-ic" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M2 2h9v3M2 2v9h3" fill="none" stroke="currentColor" stroke-width="1.3"/>'
            '<path d="M7 7l7 3-3 1-1 3z" fill="currentColor"/></svg></span>'
            '<span class="dt-ic" aria-hidden="true"><svg viewBox="0 0 16 16"><rect x="4.5" y="1.5" width="7" height="13" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/>'
            '<path d="M7 12.5h2" stroke="currentColor" stroke-width="1.3"/></svg></span><span class="dt-sep"></span>')


def dt_tabs(active):
    tabs = "".join(f'<span class="dt-tab{" on" if t == active else ""}">{t}</span>' for t in DT_TABS)
    return (f'<div class="dt-bar">{DT_ICONS}{tabs}<span class="dt-grow"></span>'
            '<span class="dt-ic" aria-hidden="true"><svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="2.3" fill="none" stroke="currentColor" stroke-width="1.3"/>'
            '<path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2M3.4 3.4l1.4 1.4M11.2 11.2l1.4 1.4M3.4 12.6l1.4-1.4M11.2 4.8l1.4-1.4" stroke="currentColor" stroke-width="1.3"/></svg></span>'
            '<span class="dt-ic" aria-hidden="true">&#8942;</span><span class="dt-ic" aria-hidden="true">&#10005;</span></div>')


def tag(name, attrs=(), close=None, selfclose=False, text=None):
    """One opening tag as DevTools draws it. attrs: (name, value|None, flash)."""
    a = ""
    for at in attrs:
        n, v = at[0], at[1]
        flash = len(at) > 2 and at[2]
        val = "" if v is None else f'=<span class="av">"{html.escape(v, quote=False)}"</span>'
        seg = f' <span class="an">{n}</span>{val}'
        a += f'<span class="fl">{seg}</span>' if flash else seg
    s = f'<span class="tg">&lt;{name}</span>{a}<span class="tg">&gt;</span>'
    if text is not None:
        s += f'<span class="tx">{html.escape(text)}</span>'
    if close:
        s += f'<span class="tg">&lt;/{close}&gt;</span>'
    return s


def row(depth, content, tri=None, sel=False, dim=False):
    t = {"open": "&#9662;", "closed": "&#9656;", None: ""}[tri]
    cls = "dt-row" + (" sel" if sel else "") + (" dim" if dim else "")
    eq = '<span class="eq"> == $0</span>' if sel else ""
    return f'<div class="{cls}" style="--d:{depth}"><span class="tri">{t}</span>{content}{eq}</div>'


def elements(rows, crumbs, height=None):
    st = f' style="max-height:{height}px"' if height else ""
    cr = "".join(f'<span class="cr{" on" if i == len(crumbs) - 1 else ""}">{html.escape(c)}</span>' for i, c in enumerate(crumbs))
    return f'<div class="dt-tree"{st}>{"".join(rows)}</div><div class="dt-crumbs">{cr}</div>'


def console(lines, drawer=False):
    """lines: (kind, text, src). kind: log | in | out | warn."""
    out = []
    for kind, text, src in lines:
        s = f'<span class="src">{src}</span>' if src else ""
        out.append(f'<div class="cl {kind}"><span class="cg">{"&#8250;" if kind == "in" else ("&#8249;&middot;" if kind == "out" else "")}</span>'
                   f'<span class="cmsg">{text}</span>{s}</div>')
    head = ('<div class="dt-dhead"><span class="dt-tab on">Console</span><span class="dt-tab">Issues</span><span class="dt-grow"></span>'
            '<span class="dt-ic" aria-hidden="true">&#10005;</span></div>') if drawer else ""
    tools = ('<div class="dt-ctools"><span class="dt-ic" aria-hidden="true">&#8856;</span><span class="sel">top &#9662;</span>'
             '<span class="flt">Filter</span><span class="sel">Default levels &#9662;</span></div>')
    return f'{head}{tools}<div class="dt-console">{"".join(out)}<div class="cl in"><span class="cg">&#8250;</span><span class="caret"></span></div></div>'


def devtools(active, inner, cap, md):
    return RAW(f'<figure class="dl-dt"><div class="dt" role="img" aria-label="{html.escape(plain(cap))}">{dt_tabs(active)}{inner}</div>'
               f'<figcaption>{inline(cap)}</figcaption></figure>', "DevTools: " + md)


def S(s):
    return f'<span class="s">{html.escape(s)}</span>'


def N(s):
    return f'<span class="n">{html.escape(str(s))}</span>'


IFRAME_CLASSES = "docs-texteventtarget-iframe docs-offscreen-z-index docs-texteventtarget-iframe-negative-top"
IFRAME_DESC = "IFRAME." + IFRAME_CLASSES.replace(" ", ".") + " src=about:blank"

DT_PASTE_TARGET = devtools("Elements", elements([
    row(0, tag("body", [("dir", "ltr"), ("role", "application"), ("class", "docs-gm docsCommonWiz docs-material docs-grille-gm3 has-right-rail"),
                         ("itemscope", None), ("itemtype", "http://schema.org/CreativeWork/PresentationObject"), ("jsaction", "…")]), "open"),
    row(1, tag("iframe", [("class", "docs-domreader-iframe")]) + '<span class="tx">…</span><span class="tg">&lt;/iframe&gt;</span>', "closed", dim=True),
    row(1, tag("iframe", [("class", IFRAME_CLASSES), ("scrolling", "no"), ("src", "about:blank"), ("style", "contain: strict;")]), "open"),
    row(2, '<span class="doc">#document (about:blank)</span>', "open"),
    row(3, tag("html"), "open"),
    row(4, tag("head") + '<span class="tx">…</span><span class="tg">&lt;/head&gt;</span>', "closed"),
    row(4, tag("body", [("role", "presentation")]), "open"),
    row(5, tag("div", [("tabindex", "0"), ("spellcheck", "false"), ("autocapitalize", "off"), ("autocorrect", "off"), ("role", "textbox"),
                        ("aria-label", "Document content"), ("contenteditable", "true"), ("aria-readonly", "true")]), "open", sel=True),
    row(6, tag("div", [("aria-multiselectable", "true"), ("role", "tree"), ("aria-goog-editable", "false"), ("aria-orientation", "horizontal")])
        + '<span class="tx">…</span><span class="tg">&lt;/div&gt;</span>', "closed"),
    row(5, '<span class="tg">&lt;/div&gt;</span>'),
    row(5, tag("div", [("id", "docs-texteventtarget-descendant"), ("role", "group")], close="div")),
    row(4, '<span class="tg">&lt;/body&gt;</span>'),
    row(3, '<span class="tg">&lt;/html&gt;</span>'),
    row(1, '<span class="tg">&lt;/iframe&gt;</span>'),
    row(1, tag("div", [("class", "goog-menu goog-menu-vertical docs-material")]) + '<span class="tx">…</span><span class="tg">&lt;/div&gt;</span>', "closed", dim=True),
], ["html", "body", "iframe.docs-texteventtarget-iframe.docs-offscreen-z-index…", "#document", "html", "body", "div"]) + console([
    ("log", "[svg2slides] drop event fired, files: " + '<span class="dim">(1)</span> [' + S("'calibration-test.svg'") + "]", "content.js:565"),
    ("log", "[svg2slides] beginInsertFlow, isPyodideReady() = " + N("true"), "content.js:388"),
    ("log", "[svg2slides] click 2 (copy) fired at " + N(812) + " " + N(402) + " — activeElement before: " + html.escape(IFRAME_DESC) + " — eagerBundle ready? " + N("true"), "content.js:474"),
    ("log", '[svg2slides] execCommand("copy") returned ' + N("true") + " — activeElement right after (pre-restore): DIV", "content.js:140"),
], drawer=True),
    "DevTools on a Slides editor tab. The node that takes the paste is two documents down: a `role=\"textbox\"` div inside the hidden iframe. Console lines are the extension's own diagnostic logging, `writeClipBundleLogged()` in content.js.",
    "Slides' paste target is div[role=textbox][aria-label='Document content'] inside iframe.docs-texteventtarget-iframe (src about:blank).")

DT_DUP_IDS = devtools("Console", console([
    ("in", "location.hash", None),
    ("out", S("'#slide=id.g3f5b847630c_3_1'"), None),
    ("in", "document.querySelectorAll(" + S("'#editor-h2ecb9452e01d6573_45_0'") + ").length", None),
    ("out", N(2), None),
    ("in", "[...document.querySelectorAll(" + S("'#editor-h2ecb9452e01d6573_45_0'") + ")].map(g =&gt; Math.round(g.getBoundingClientRect().width))", None),
    ("out", '<span class="dim">(2)</span> [' + N(0) + ", " + N(54) + "]", None),
    ("in", "document.getElementById(" + S("'editor-h2ecb9452e01d6573_45_0'") + ").getBoundingClientRect().width", None),
    ("out", N(0), None),
]), "Theme builder open on layout `g3f5b847630c_3_1`. One object, two drawings: the first one in the document is the hidden one.",
    "theme object editor-h2ecb9452e01d6573_45_0 appears twice; widths 0 and 54; getElementById returns the hidden one.")

MAIN_D = "M 174572 72545 C 174943 72545 175261 72567 175528 72611 L 175038 77271 C 175780 76670 176557 76216 177372 75908 178187 7…"
DT_SHAPE_PATHS = devtools("Elements", elements([
    row(0, tag("g", [("id", "editor-h5577eefd98ff270_0_6")]), "open"),
    row(1, tag("g"), "open"),
    row(2, tag("g"), "open"),
    row(3, tag("path", [("fill", "#99CCCC"), ("fill-opacity", "1"), ("d", MAIN_D)], close="path"), sel=True),
    row(2, '<span class="tg">&lt;/g&gt;</span>'),
    row(2, tag("g"), "open"),
    row(3, tag("path", [("fill", "#000"), ("fill-opacity", "0"), ("stroke", "#000"), ("stroke-opacity", "0"), ("stroke-width", "3641.41592920354"),
                         ("stroke-linecap", "round"), ("stroke-linejoin", "round"), ("stroke-miterlimit", "10"), ("pointer-events", "visiblePainted"),
                         ("d", MAIN_D)], close="path")),
    row(2, '<span class="tg">&lt;/g&gt;</span>'),
    row(1, '<span class="tg">&lt;/g&gt;</span>'),
    row(0, '<span class="tg">&lt;/g&gt;</span>'),
], ["svg", "g", "g#editor-h5d3366b4bdf6d707_10_6", "g#editor-h5577eefd98ff270_0_6", "g", "g", "path"]),
    "One shape on the canvas. The first path is what you see. The second is the hit area: same outline, both opacities 0.",
    "a shape draws as a visible path plus a transparent hit-area path.")

DT_DEV_RELOAD = devtools("Console", console([
    ("in", "document.documentElement.dataset.svg2sVersion", None),
    ("out", S("'1.4.4'"), None),
    ("in", "document.dispatchEvent(" + '<span class="kw">new</span>' + " Event(" + S("'svg2slides-dev-reload'") + "))", None),
    ("out", N("true"), None),
]), "The page asks the extension to reload itself, then the tab reloads with the next build. No trip to chrome://extensions.",
    "dispatching svg2slides-dev-reload reloads the unpacked build.")

STAR_D = "M 193040 90205.5815 L 231849 90205.5815 243842 32725.5815 255834 90205.5815 294644 90205.5815 263246 112989.58…"
DT_JOIN = devtools("Elements", elements([
    row(0, tag("g", [("id", "filmstrip-slide-1-h5d3366b4bdf6d707_15_4")]), "open"),
    row(1, tag("path", [("fill", "#FFC700"), ("fill-opacity", "1"), ("stroke", "#1C1F21"), ("stroke-opacity", "1"), ("stroke-width", "1016"),
                         ("stroke-linecap", "butt"), ("stroke-linejoin", "round"), ("stroke-miterlimit", "8"), ("d", STAR_D)], close="path"), sel=True),
    row(0, '<span class="tg">&lt;/g&gt;</span>'),
], ["svg", "g", "g.punch-filmstrip-thumbnail", "g#filmstrip-slide-1-h5d3366b4bdf6d707_15_4", "path"]),
    "A bordered star as Slides draws it in the filmstrip. Prop 23 isn't set, so the join is `round` and the miter limit 8.",
    "a stroked star drawn with stroke-linejoin=round and stroke-miterlimit=8 because prop 23 is unset.")

INSPECTOR = RAW(
    '<figure class="dl-win"><div class="win"><div class="win-bar"><i></i><i></i><i></i><span>clipboard-inspector.html</span></div>'
    '<div class="insp"><h4>Slides clipboard inspector</h4><div class="insp-box">Click here, then paste (Cmd+V)</div>'
    '<pre>types: ["application/x-vnd.google-docs-drawings-object+wrapped"]\n\n'
    '--- type=application/x-vnd.google-docs-drawings-object+wrapped (261 chars) ---\n'
    + html.escape('{"data":"{\\"resolved\\":[[3,\\"ga7552b0c483\\",1,[1,0,0,1,94107,27432],[8,116586,9,116586,12,[[1,1,[0,2,1,6,3,12,5,0],'
                  '[0,0,58293,0,116586,0,116586,58293,116586,87440,87440,116586,58293,116586,29146,116586,0,87440,0,58293],[],0]],'
                  '14,1,15,\\"#3366CC\\",18,0,23,0]]]}"}') +
    '</pre></div></div><figcaption>What the encoder at <a href="' + GH("17a0c25") +
    '">17a0c25</a> writes for <code>calibration-test.svg</code>, read back in the inspector. 261 characters, one shape. The path metadata, <code>[0,2,1,6,3,12,5,0]</code>, reads '
    'Move, three Lines, two Cubics, Close.</figcaption></figure>',
    "Figure: clipboard inspector showing the 261-character payload for calibration-test.svg, path metadata [0,2,1,6,3,12,5,0].")


def size_bars():
    return RAW(
        '<figure class="dl-bars">'
        '<div class="bar"><span class="bl">1.2.0</span><span class="bt"><span class="seg py" style="width:92.6%">Pyodide 13.8 MB</span>'
        '<span class="seg rest" style="width:7.4%"></span></span><span class="bv">14.9 MB</span></div>'
        '<div class="bar"><span class="bl">1.3.0</span><span class="bt"><span class="seg rest" style="width:7.1%"></span></span><span class="bv">1.06 MB</span></div>'
        '<figcaption>Unpacked extension size, before and after the JavaScript port. Zipped, 1.3.0 is about 385 KB.</figcaption></figure>',
        "Figure: unpacked size 14.9 MB (13.8 MB Pyodide) in 1.2.0 vs 1.06 MB in 1.3.0.")


# -------------------------------------------------------------- code
S_CUSTGEOM = r"""
sp = etree.fromstring(
    f'<p:sp xmlns:p="{_P}" xmlns:a="{_A}">'
    ...
    f'<a:custGeom>'
    f'<a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
    f'<a:rect l="0" t="0" r="r" b="b"/>'
    f'<a:pathLst/>'
    f'</a:custGeom>'
    f'<a:solidFill><a:srgbClr val="{hx}"/></a:solidFill>'
"""

S_PLIST = r"""
<key>StartInterval</key>
<integer>5</integer>
<key>ThrottleInterval</key>
<integer>1</integer>
"""

S_DRIVE = r"""
-        .create(body=meta, media_body=media, fields="id,webViewLink")
+        .create(body=meta, media_body=media, fields="id,webViewLink",
+                supportsAllDrives=True)
"""

S_GEOM = r"""
# stroke_to_outline(): half-width miter offset at each vertex
offset = (n1 + n2) * hw / dot(n1, n1 + n2)

# _arc_to_cubics(): split at 90°, one cubic per slice
α = sin(dθ) · (√(4 + 3·tan²(dθ/2)) − 1) / 3
"""

S_NATIVE_TYPES = r"""
'text/plain': ' ',
'text/html': ... '<b style="font-weight:normal;" id="docs-internal-guid-…">' ...,
'application/x-vnd.google-docs-internal-clip-id': str(uuid.uuid4()),
'application/x-vnd.google-docs-drawings-object+wrapped': '{"data": …}'
"""

S_CALIB = r"""
- EMU_PER_UNIT=30: the Slides-internal position unit, confirmed via a
  controlled experiment — a native 75x75px rectangle placed at the slide's
  true top-left produced widthScale=0.2381 (=23812.5/100000) and x=y=0;
  75px * 9525 EMU/px = 714375 EMU; 714375 / 23812.5 = exactly 30.
"""

S_PATHMETA = r"""
     def emit(opcode, pts):
+        # path_metadata is a FLAT array of alternating (opcode, coordCount)
+        # numbers — NOT nested [opcode,count] pairs. Confirmed against a
+        # real working payload: [0,2,1,6,3,12,5,0], not [[0,2],[1,6],...].
         n = 2 * len(pts)
-        if path_metadata and path_metadata[-1][0] == opcode:
-            path_metadata[-1][1] += n
+        if path_metadata and path_metadata[-2] == opcode:
+            path_metadata[-1] += n
         else:
-            path_metadata.append([opcode, n])
+            path_metadata.append(opcode)
+            path_metadata.append(n)
"""

S_FOCUS = r"""
function focusSlidesTextbox(iframeEl) {
  if (!iframeEl || iframeEl.tagName !== 'IFRAME') return false;
  try {
    const innerDoc = iframeEl.contentDocument;
    if (!innerDoc) return false;
    const textbox = innerDoc.querySelector('[contenteditable="true"][role="textbox"]');
    if (!textbox) return false;
    textbox.focus();
    return true;
  } catch (err) {
    console.warn('[svg2slides] focusSlidesTextbox threw:', err);
    return false;
  }
}
"""

S_MANIFEST = r"""
-  "version": "1.0.0",
+  "version": "1.0.1",
-  "permissions": ["activeTab"],
   "host_permissions": ["https://svg-to-slides-jwxfsrfexq-uc.a.run.app/*"],
"""

S_DROPLET = r"""
-- PNG to SVG droplet
-- Drag PNG files (or folders of PNGs) onto the app icon to trace them to SVG.
-- Wraps ~/.local/bin/png_to_svg.sh

property scriptPath : "/Users/joe/.local/bin/png_to_svg.sh"
property toolPath : "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
"""

S_SHAPETYPE = r"""
def _shape_type(path_metadata):
    if not EDITABLE_POINTS:
        return _TYPE_CUSTOM
    ops = path_metadata[::2]
    if ops.count(_OP_MOVE) > 1:
        return _TYPE_CUSTOM
    if any(op not in (_OP_MOVE, _OP_LINE, _OP_CLOSE) for op in ops):
        return _TYPE_CUSTOM
    if EDITABLE_MAX_ANCHORS is not None and _anchor_count(path_metadata) > EDITABLE_MAX_ANCHORS:
        return _TYPE_CUSTOM
    return _TYPE_POLYLINE
"""

S_PYROUND = r"""
// round(x): nearest integer, ties to even. Errors on inf/nan like Python.
function pyRound(x) {
  if (!Number.isFinite(x)) fail('cannot convert float to integer');
  const f = Math.floor(x), d = x - f;
  if (d < 0.5) return f + 0;
  if (d > 0.5) return f + 1;
  return f % 2 === 0 ? f + 0 : f + 1;
}
"""

S_PROPS = r"""
// shape props, decoded in a live deck
14 fill on        15 fill color      16 fill opacity
18 stroke on      19 stroke color    20 stroke opacity    22 weight
60 gradient kind (1 linear, 2 radial)
61 stops [[hex, 0..1], …]   62 angle (radians)   73 radial start
"""

S_RELOAD = r"""
// Unpacked (developer) copies only: let the page ask for a reload of the
// extension, so a new build on disk can be picked up without opening
// chrome://extensions. A store install has an update_url and ignores this.
chrome.runtime.onMessage.addListener((msg) => {
  if (msg && msg.dev === 'reload' && !chrome.runtime.getManifest().update_url) chrome.runtime.reload();
});
"""

S_FIGMA = r"""
// Must run inside the click: browsers only allow a clipboard write during a user gesture.
function writeClipboard(data) {
  const onCopy = (e) => { e.preventDefault(); for (const [k, v] of Object.entries(data)) e.clipboardData.setData(k, v); };
  document.addEventListener('copy', onCopy);
  const t = document.createElement('textarea');
  t.value = 'x'; t.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
  document.body.append(t); t.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (_) {}
  document.removeEventListener('copy', onCopy); t.remove();
  return ok;
}
"""

S_JOIN = r"""
-    if (paint.hasStroke) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw * scale)));
+    if (paint.hasStroke) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw * scale)), JOIN_KEY, JOINS.miter);
     else props.push(18, 0, 23, 0);
 ...
+  const JOIN_KEY = 23, MITER_KEY = 21, CAP_KEY = 24;
+  const JOINS = { miter: 0, round: 1, bevel: 2 }, CAPS = { butt: 0, round: 1, square: 2 };
"""


def code_label(path, h):
    return f'{path} &middot; <a href="{GH(h)}">{h}</a>'


# ------------------------------------------------------------- entries
ENTRIES = [
    dict(id="2026-12-10", date="2026-12-10", time="17:55", title="Every outline had round corners", blocks=[
        P("Zoom into any bordered rectangle in Slides and the corners are slightly round. Slides has no menu for line joins, so it looked like a given. It isn't. The shape data carries a join; there's just no button for it."),
        P("Probed live: prop `23` is the join (0 miter, 1 round, 2 bevel), `21` the miter limit, `24` the cap (0 flat, 1 round, 2 square). Left unset, Slides draws round joins, a miter limit of 8 and flat ends. The canvas writes all three onto the path it draws, so DevTools shows exactly what a payload did."),
        DT_JOIN,
        P("Every unstroked shape this extension has pasted since [July 16](#2026-07-16-0042) carries `18,0,23,0`. That pair got read as &ldquo;no stroke&rdquo;, and 23 was dropped whenever a stroke went on. It was the join all along."),
        CODE(code_label("extension/slides-bridge.js", "b12b2ef"), S_JOIN, diff=True),
        P("Anything the extension strokes now gets a miter join unless the shape already has one. A new Stroke corners and ends flyout sets joins and caps on any shape, Slides' own included."),
        P("What finding out cost: a batch of guessed keys (26, 29, 50 and up) put the scratch deck into &ldquo;Can't sync your changes&rdquo;. Revert changes was the only way out. Probe on a throwaway copy, a few keys at a time, and watch the sync banner."),
        P("Same evening, outlined bold Anton had soft corners too. Anton has no bold face, so Chrome fakes one by growing each glyph with miter joins, limit 4. Outline text grew it with round joins. It now lands on the same pixels as Chrome's."),
        P("Also an experiment: every extension window can be dragged out of the way. Alt-drag from anywhere, double-click to put it back."),
        COMMITS_("b12b2ef", "635e098", "5ab3d2c"),
    ]),
    dict(id="2026-12-08", date="2026-12-08", time="19:23", title="The July trick, inside Figma", blocks=[
        P("Surveyed the open-license icon sets first: about 556,000 icons, 95% convert cleanly. 549,000 of them are on [/icons](/icons) now, searchable, and each one copies straight into Slides."),
        P("Then a Figma plugin. Figma's plugin panels have no `navigator.clipboard`, which puts us back where the extension was in July: convert ahead of time, then write the clipboard inside the click, with a copy event and `execCommand`."),
        CODE(code_label("figma-plugin/src/ui.html", "3a3e8fd"), S_FIGMA),
        P("Actual size maps 1 px to 0.75 pt and shrinks to fit the slide. The plugin has no network access."),
        COMMITS_("9736a7e", "ee423a9", "3a3e8fd"),
    ]),
    dict(id="2026-12-07", date="2026-12-07", time="21:26", title="Asking for a rating, at most twice", tag="1.4.1", blocks=[
        P("1.4.1 asks for a Chrome Web Store rating after 5 confirmed inserts and 3 days. At most twice, never alongside the What's new card. The counts live in `chrome.storage.local`, and nothing is sent unless a link is clicked."),
        P("Uninstalling opens a short feedback page with the version in the URL. No new permissions."),
        COMMITS_("e8daa46"),
    ]),
    dict(id="2026-11-22", date="2026-11-22", time="12:14", title="Six builds before lunch", tag="1.4", blocks=[
        P("1.4.0 dev at 09:49, 1.4.5 at 12:14. In between: a color picker and gradient builder, Replace a color across the deck, live previews, and masks that keep their shape."),
        P("Gradients came first, decoded in a live deck. Stops have to start at 0 and end at 1, or Slides drops prop 61 without a word."),
        CODE("decoded, Nov 22", S_PROPS),
        P("Live preview leans on how Slides draws a shape. Each object's group holds a visible path, then a hit-area path with both opacities at 0. Change the visible path's attributes and the slide repaints at once, until Slides redraws it."),
        DT_SHAPE_PATHS,
        P("Why 1.4.3 felt slow: the still copy of the slide that hides each intermediate step was also swallowing the extension's own clicks. Every selection fell back to tabbing through the slide, and objects inside groups couldn't be reached at all. 1.4.4 made the copy click-through."),
        P("Also a dev-only reload. Chrome doesn't re-read an unpacked content script when the tab reloads, so the page asks the background worker to reload the extension. Store installs have an `update_url` and ignore it."),
        CODE(code_label("extension/background.js", "50e8d4f"), S_RELOAD),
        DT_DEV_RELOAD,
        COMMITS_("096f52f", "2803139", "6789b0d", "3086f3e", "50e8d4f", "c35db9f"),
    ]),
    dict(id="2026-11-21", date="2026-11-21", time="22:03", title="Zero of 600", tag="1.3.1", blocks=[
        P("Lucide, Feather, Heroicons outline and Tabler outline all set `stroke` on the root `<svg>` and let every path inherit it. 1.3.0 didn't inherit, so those icons pasted nothing. Sampled 200 from each set: 0 converted."),
        P("1.3.1 inherits `stroke` and `stroke-width`, reads `<style>` class rules from Illustrator exports, `hsl()`, `currentColor` through `color`, and `<use>`. Strokes become ribbons unioned into one outline, with real round caps and joins. Minified sets write arc flags with no separator, `a2 2 0 012 2`; those parse now too."),
        P("Measured on 150 icons from each of the four sets: 599 of 600 match their source. About 25 ms an icon."),
        COMMITS_("c25e064", "036b112"),
    ]),
    dict(id="2026-11-20", date="2026-11-20", time="06:58", title="1.3.0 submitted", tag="1.3.0", blocks=[
        P("Submitted to the Chrome Web Store: the toolbar, pen, masks, combine, align, Layers, outline stroke and text, and the command palette. Chrome access is Slides pages plus `storage`."),
        P("Shipped [/docs](/docs) the same morning, 57 pages, laid out like a 1990s Microsoft manual."),
        COMMITS_("cd54d3e", "779550d"),
    ]),
    dict(id="2026-11-19-2213", date="2026-11-19", time="22:13", title="Python out", blocks=[
        P("The extension was 14.9 MB. 13.8 MB of that was Pyodide, Python compiled to WebAssembly, starting up on every Slides tab to run two files of Python."),
        P("Ported both to JavaScript line for line, Python's habits included: `round()` ties to even, `float()` parsing, the same errors on a `10px` width or a zero-size viewBox, CPython 3.12's `math.hypot`."),
        CODE(code_label("extension/svg-convert.js", "779550d"), S_PYROUND),
        P("Checked against the old Pyodide build in headless Chrome: all 138 SVGs in the repo produce byte-identical payloads. Of 3,000 random SVGs, 3 differ, all perfect half-ellipse arcs where the last bit of `pow()` picks a different number of curve pieces."),
        size_bars(),
        P("The server fallback and its host permission went too. SVGs don't leave the browser."),
        P("One build wouldn't load: Chrome said the file &ldquo;isn't UTF-8 encoded&rdquo;. It was. A regex held a literal U+FFFF, and Chrome refuses content scripts that contain Unicode noncharacters."),
        P("22:40: small drops keep their detail. Slides stores pasted points as given and resizes by changing the transform, so points baked at drop size were all the detail a shape would ever have. Points now go in a frame of about 100,000 units and the transform scales them down. Slides keeps 4 decimals of scale (0.047625 came back 0.0476), so the scale gets rounded first."),
        COMMITS_("779550d"),
    ]),
    dict(id="2026-11-19-2033", date="2026-11-19", time="20:33", title="Same id, twice", blocks=[
        P("Layers has to find each object's drawing. Slides draws the current page as `g#editor-<pageId>`, with each object as a `g#editor-<objectId>` inside it. Pages visited earlier stay in the DOM at zero size."),
        P("The ids aren't unique. A theme object is drawn on every page that uses it, under the same id each time. With the theme builder open, one object existed twice: in a hidden slide page and on the layout, 54 px wide. `getElementById` returned the hidden one."),
        DT_DUP_IDS,
        P("Rule since: look objects up inside the current page, never the document."),
        P("Also 20:33: &ldquo;Couldn't find Theme builder in the View menu.&rdquo; The menu was opened from a `pointerup` handler, then the rest of that same click arrived and closed it. Wait about 150 ms, then retry."),
        COMMITS_("779550d"),
    ]),
    dict(id="2026-11-16", date="2026-11-16", time="06:51", title="MIT to PolyForm Strict", blocks=[
        P("Relicensed the repo from MIT to [PolyForm Strict 1.0.0](https://polyformproject.org/licenses/strict/1.0.0/). The source stays public and readable. Use is noncommercial only. The extension stays free."),
        COMMITS_("2fa04ae"),
    ]),
    dict(id="2026-11-14", date="2026-11-14", time="13:42", title="Edit points has no curves", tag="1.2.0", blocks=[
        P("The third slot of a shape entry is its type. Everything pasted so far was `1`, a plain custom shape. `138` is Slides' polyline tool: paste as 138 and Slides' own Edit points switches on."),
        P("Then drag a point. Slides' point editor has no Bézier model:"),
        UL("Curves: the first drag rewrites the whole path as one Line run, `[0,2,1,222,5,0]` for an S. Every control point becomes a corner.",
           "Holes: subpaths merge into one, bridged by stray diagonal edges.",
           "Type `154`, the curve tool, ignores Cubic opcodes and draws its own spline through every coordinate. A four-cubic circle pastes as a lumpy squircle."),
        P("So 138 goes only to straight-line, single-outline shapes under 150 points."),
        CODE(code_label("cloud/slides_clip.py", "224d953"), S_SHAPETYPE),
        P("Everything else gets our own editor. Double-click a shape and an overlay opens on the slide: anchors, handles, pen, undo, zoom. Done swaps the shape in place. The button said Edit as SVG at 13:32 and Edit Shape by 13:59."),
        VIDEO("/static/whats-new/edit-points.mp4", "/static/whats-new/edit-points.jpg",
              "Double-clicking the Vacay palm tree in Google Slides and dragging its points and curve handles",
              "The Vacay palm tree in Edit Shape at 225%, recorded for the 1.2 release."),
        P("13:42: at Slides zoom above Fit, `#workspace` is the whole zoomed page and runs off-screen. The editor measured it, clipped itself to a sliver, and the shape vanished. It measures `#workspace-container` now, clamped to the window."),
        P("1.2.0 also drops the ⌘V step. Dropped SVGs land on click."),
        COMMITS_("224d953", "b4e9e97", "5a383cc", "07af23d"),
    ]),
    dict(id="2026-11-07", date="2026-11-07", time="08:23", title="Three instances, light only", blocks=[
        P("Capped Cloud Run at three instances so ad-driven traffic spikes can't run up the bill. The whole thing costs about $10 a month to run."),
        P("Reddit's in-app browser forced dark mode onto the site and broke it. The site is light only now: `color-scheme: light only`."),
        COMMITS_("3670c66", "7063cab", "6460522"),
    ]),
    dict(id="2026-10-25", date="2026-10-25", time="18:07", title="Launch film, new homepage", blocks=[
        P("Final render of the launch film at 18:07, in 1080p60 and 2160p60. The full cut reached v9 this afternoon."),
        P("Six minutes earlier the extension's splash page became the homepage, with six Lottie loops from the film's scenes: install, drop, recolor, scale, reuse, sign-off. The converter moved to [/convert](/convert)."),
        COMMITS_("0317b59"),
    ]),
    dict(id="2026-10-20", date="2026-10-20", time="23:04", title="Seven animatics, one night", blocks=[
        P("Voiceover mix locked at 23:04. Animatic v1 at 23:26, v7 at 01:44."),
        P("`svgslides_mark_final.svg` saved at 23:41: the amber SVG + square. That's the mark."),
    ]),
    dict(id="2026-08-02", date="2026-08-02", time="18:10", title="A droplet for PNGs", blocks=[
        P("Not everything arrives as an SVG. Wrapped May's tracing script, `png_to_svg.sh` (ImageMagick and potrace), in an AppleScript droplet. Drag PNGs, or a folder of them, onto the app icon and get SVGs back."),
        CODE("png_to_svg_droplet.applescript", S_DROPLET),
    ]),
    dict(id="2026-07-29", date="2026-07-29", time="05:35", title="Live", blocks=[
        P("SVG ➔ Slides is live on the Google Workspace Marketplace. The extension's Chrome Web Store listing is up, and [svgslid.es/chrome](/chrome) points at it."),
        P("Site type changed at 05:35: Overpass headlines, Verdana body. Early web 2.0, the Basecamp lineage. Barlow Semi Condensed and Inter lasted a week."),
        COMMITS_("04a49a1", "7a5e069"),
    ]),
    dict(id="2026-07-28", date="2026-07-28", time="22:12", title="Review notes", blocks=[
        P("Marketplace review asked for two things: a support page, and the backend listed in `urlFetchWhitelist`."),
        P("`svgslid.es/chrome` redirects to the Web Store listing. A bare redirect previews as nothing in chat apps, so it's a real page with OpenGraph tags and a JavaScript redirect. The meta refresh came out seven minutes later."),
        COMMITS_("c7326db", "2879af7", "c8fa21f", "80e93c4"),
    ]),
    dict(id="2026-07-26", date="2026-07-26", time="10:24", title="Shot list", blocks=[
        P("Planned the launch animations: Import, Edit, Reuse. 30 fps, 16:9, one simplified Slides set shared by all three. The demo is the Vacay.com pitch deck, and the file chip reads `vacay_com.svg`."),
        P("Exported each interaction state as its own layer: cursor, copy cursor, copy badge, selection, drop plus, fill popup, active swatch, snap guide."),
    ]),
    dict(id="2026-07-24", date="2026-07-24", time="22:53", title="Rejected: activeTab", tag="1.0.1", blocks=[
        P("The Chrome Web Store rejected 1.0.0 for requesting `activeTab` without using it. It was left over from the popup cut two days earlier. The extension calls no `chrome.*` API at all."),
        CODE(code_label("extension/manifest.json", "2be6a46"), S_MANIFEST, diff=True),
        COMMITS_("2be6a46"),
    ]),
    dict(id="2026-07-22", date="2026-07-22", time="22:35", title="One purpose", tag="1.0.0", blocks=[
        P("Cut the popup and the bulk uploader. The extension does one thing: take an SVG dropped on a Slides tab. No toolbar icon. One purpose is easier to review and needs fewer permissions."),
        P("Pyodide is vendored into the extension, about 13 MB, so conversion runs in the page. The server endpoint is the fallback."),
        P("New icon set for the extension, a yellow SVG mark for the site, and site type in Barlow Semi Condensed and Inter."),
        COMMITS_("dd7fcce", "fd77279"),
    ]),
    dict(id="2026-07-18", date="2026-07-18", time="10:22", title="The paste target is inside an iframe", blocks=[
        P("Started a Chrome extension at 09:52. By 10:22 the plan to find Slides' canvas in the DOM was gone. Placement is estimated from the window size and Slides' default layout, fitted to 20% of the slide. True native size was the worse default anyway: a 16 px icon pastes as a speck, a 2,000 px logo runs off the slide."),
        P("Drag and drop is the whole UI. A capture-phase `drop` listener on `document` claims .svg files before Slides sees them; every other drop goes through untouched. A ghost follows the cursor, click to place, click again to copy, ⌘V."),
        P("Then paste stopped working, for most of the day. Slides' paste target is a hidden iframe, `docs-texteventtarget-iframe`, and inside it a contenteditable div labeled &ldquo;Document content&rdquo;. Focusing the iframe from the parent page leaves the inner document sitting on `body`. The div has to be focused directly."),
        DT_PASTE_TARGET,
        CODE(code_label("extension/content.js", "dd7fcce"), S_FOCUS),
        P("Any visible element the extension added that could take focus broke paste too. One of them was the hint tooltip: &ldquo;It's the tooltip!&rdquo; The UI is cursor states and a small HUD now, no buttons."),
        P("Two more rules. The async Clipboard API prefixes custom types with `web `, confirmed by reading one back, so it can't write the type Slides reads. And `execCommand('copy')` only works inside a synchronous user gesture, so the file converts in the page the moment it's dropped. A server round trip at click time would close the window."),
        flows("Why conversion runs in the page.",
              ("In the page", flow(("Drop", "conversion starts"), ("Click 1", "place"), ("Click 2", "copy, same gesture", "ok"), ("⌘V", "", "ok"))),
              ("Via server", flow(("Drop", ""), ("Click 2", "request sent"), ("Response", "gesture is over", "bad"), ("copy fails", "", "bad")))),
        COMMITS_("753ac3c", "e5f2c0b", "dd7fcce"),
    ]),
    dict(id="2026-07-16-0714", date="2026-07-16", time="07:14", title="⌘V is the feature", blocks=[
        P("05:09, drafted the reply to the reviewer: `presentations` is gone from the project, the scope list included. Three scopes left: `presentations.currentonly`, `script.external_request`, `script.container.ui`."),
        P("The add-on can't paste for you; browsers block programmatic paste. So the dialog's whole job is getting someone to press ⌘V. It converts on drop, focuses Copy, then shows a green Paste to slide card that stays until the next keypress. A card on a timer could vanish before anyone read it."),
        COMMITS_("a9da6a0", "639357d", "9444d88"),
    ]),
    dict(id="2026-07-16-0042", date="2026-07-16", time="00:42", title="Copies fine, pastes nothing", blocks=[
        P("The payload goes on the clipboard. Slides accepts the paste. Nothing appears. No error, nothing in the console. Midnight, by commit:"),
        UL(f'23:58 &middot; matched a native copy harder: dct, ds, cses, sm, autotext_content. <a href="{GH("a0ad56a")}">a0ad56a</a>',
           f'00:05 &middot; 4-decimal scale, integer positions. <a href="{GH("eeeb3b0")}">eeeb3b0</a>',
           f'00:20 &middot; threw that out for the minimal structure SketchyShapes uses. <a href="{GH("1ca72c9")}">1ca72c9</a>',
           f'00:27 &middot; dropped text/plain, text/html and the clip id. <a href="{GH("e4c31d6")}">e4c31d6</a>',
           f'00:42 &middot; flat pathMetadata, plus a missing <code>[1, 1]</code> prefix. That was it. <a href="{GH("17a0c25")}">17a0c25</a>'),
        P("Copying a native capture more faithfully was the wrong direction. The way out was [Tikolu/SketchyShapes](https://github.com/Tikolu/SketchyShapes), an open-source converter whose much smaller payload pastes fine. Compared byte for byte: path metadata has to be one flat array, and the path record starts `[1, 1, …]`."),
        CODE(code_label("cloud/slides_clip.py", "17a0c25"), S_PATHMETA, diff=True),
        INSPECTOR,
        P("Pasted: a real shape on the slide, editable. Kept going: thumbnails in the dialog to match Slides' own import picker, one group per SVG, a toolbar icon. Last commit 01:30."),
        COMMITS_("1ca72c9", "e4c31d6", "17a0c25", "cf59cce", "eb68113"),
    ]),
    dict(id="2026-07-15", date="2026-07-15", time="22:25", title="Scope denied. Write the clipboard.", blocks=[
        P("Google refused the full `presentations` scope: &ldquo;not a supported use case for Full Slides Access APIs.&rdquo; The add-on opens a second file, so it needs it. Appeal, or find another way in."),
        P("Another way in: copy a shape in Slides and it goes on the clipboard under Slides' own MIME type, as JSON. Paste that back and Slides builds the shape. If the add-on writes that JSON and the user pastes, the insert never touches the Slides API."),
        CODE("what a native copy carries, as the first encoder mirrored it", S_NATIVE_TYPES),
        P("Built `clipboard-inspector.html` to read them: a contenteditable box that dumps every type on paste."),
        P("Calibrated against a native rectangle, 75 × 75 px at the slide's top-left:"),
        CODE(code_label("cloud/slides_clip.py", "5d15ee8"), S_CALIB),
        flows("Same file, two routes into the open slide.",
              ("June", flow(("SVG", ""), ("Cloud Run", ".pptx"), ("Drive", "upload"), ("SlidesApp.openById()", "clone into slide"), ("scope: `presentations`", "refused", "badb"))),
              ("July", flow(("SVG", ""), ("Cloud Run", "clipboard JSON"), ("copy event", "setData"), ("⌘V", "native shapes", "ok"), ("scope: `presentations.currentonly`", "reads slide size only", "okb")))),
        P("23:42: the container crashed on boot. The Dockerfile never copied `slides_clip.py`."),
        COMMITS_("5d15ee8", "242d6b6"),
    ]),
    dict(id="2026-07-06", date="2026-07-06", title="Seven days", blocks=[
        P("Converted files expire after seven days, cleared out by a daily job. Files in a Shared Drive can't change owner, so the share message tells people to make a copy. Per-user OAuth would fix ownership and reopen the scope fight. Not now."),
    ]),
    dict(id="2026-07-01", date="2026-07-01", title="Shelved: the brand library", blocks=[
        P("Wrote `LIBRARY_SPEC.md`: brand kits in a Slides sidebar, Free, Team and Org tiers, Postgres and GCS behind it. Shelved the same day. Nothing built on insertion matters until insertion clears review."),
    ]),
    dict(id="2026-06-29", date="2026-06-29", title="Withdrew the verification request", blocks=[
        P("Restricted-scope review takes four to six weeks. Withdrew it and shared test deployments with friends instead. They can use it now; the review can wait."),
    ]),
    dict(id="2026-06-28", date="2026-06-28", title="Into the open deck", blocks=[
        P("The web version still ends with a file to import. Next: a Slides add-on that puts shapes straight into the deck that's open. The simpler alternative on the table was an image. No. The whole idea is vectors in Slides."),
        P("How it works for now: the add-on sends SVGs to Cloud Run and gets a .pptx back, uploads it to Drive, opens it with `SlidesApp.openById()`, clones the shapes into the current slide, groups them and sizes them to 25% of the slide height. It works. Opening a second file needs the full `presentations` scope."),
        flows("The June route.", ("Add-on", flow(("SVG", ""), ("Cloud Run", ".pptx"), ("Drive", "upload"), ("SlidesApp.openById()", "second file"), ("clone, group, size", "25% of slide height")))),
        P("None of this is committed until July 15."),
    ]),
    dict(id="2026-06-04", date="2026-06-04", time="14:10", title="currentColor, and the letter t", blocks=[
        P("`fill=\"currentColor\"` went to the color parser, came back `None`, and the shape vanished. It resolves to the inherited fill now."),
        P("Material Symbols draws its circles with `t`, the smooth quadratic. There was no handler, so the pen never moved and every segment after it landed in the wrong place."),
        P("The bounding box counted Bézier control points, which sit outside the curve. The cancel icon's aspect ratio went from 0.78 to 1.0."),
        P("Inkscape runs only when a file has text or a real stroke. On clean fill-only icons it was rearranging things that didn't need it."),
        FIG("/static/devlog/may17-converter.png", "Six sample SVGs above, and below them what the May 17 converter produced: a star and a square with a hole come through; a stroked house and a checkmark fill solid black; two arcs flatten to a hairline; a gradient disappears.",
            "Six of the [/specs](/specs) samples rerun through the May 17 converter (<a href=\"" + GH("db87da0") + "\">db87da0</a>), rendered from its .pptx. Top: the source. Bottom: May 17. Strokes fill solid black, arcs flatten to a hairline, the gradient disappears.",
            1524, 396, "/static/devlog/may17-converter.webp"),
        P("Wrote down the why, for the site: where there should be crisp icons and logos, there are crunchy PNGs."),
        COMMITS_("913041a", "73b2df5"),
    ]),
    dict(id="2026-06-03", date="2026-06-03", time="22:04", title="Strokes, arcs, gradients, text", blocks=[
        P("Real SVGs from the wild broke it. Sixteen commits today; three of them just say &ldquo;trigger build&rdquo;."),
        P("Strokes become filled outlines, so they recolor like everything else. `stroke_to_outline()` samples each segment 20 times, offsets left and right with miter joins (bevel past 4×), and closes the ring. A closed path becomes two rings, which nonzero fill draws as a donut. Arcs convert to cubics first, one per 90° slice."),
        CODE("from the commit messages, 22308eb and 7697851", S_GEOM),
        P("`defs`, `clipPath` and `mask` no longer render, and canvas-sized background rectangles are skipped. Gradients survive into the .pptx. Text and strokes with width go through Inkscape on the server, so nobody installs anything."),
        COMMITS_("22308eb", "7697851", "09c580f", "7b633c9", "2dbc561"),
    ]),
    dict(id="2026-06-02", date="2026-06-02", time="23:47", title="Cloud Run, three walls", blocks=[
        P("A web version, so nobody needs the launchd setup: FastAPI on Cloud Run, upload SVGs, get a Drive link to the .pptx. First commit 22:27. Then, in order:"),
        UL(f'The org policy forbids service-account keys. Workload Identity instead, no key file anywhere. <a href="{GH("858f0a4")}">858f0a4</a>',
           f'gcr.io had no repository. The image went to Artifact Registry. <a href="{GH("934fc15")}">934fc15</a>',
           f'Uploads failed on quota. Service accounts have no Drive storage, so files go to a Shared Drive. <a href="{GH("3baeaad")}">3baeaad</a>'),
        CODE(code_label("cloud/drive.py", "3baeaad"), S_DRIVE, diff=True),
        P("Working at 23:47."),
        COMMITS_("5097372", "858f0a4", "934fc15", "3baeaad"),
    ]),
    dict(id="2026-05-31", date="2026-05-31", title="Mac OS 9, briefly", blocks=[
        P("Gave the converter page a Mac OS 9 skin in ChicagoFLF. Reverted it the next day for plain CSS, browser defaults, no logo."),
        P("`ChicagoFLF.ttf` still ships in `/static`. Nothing loads it."),
    ]),
    dict(id="2026-05-30", date="2026-05-30", title="svgslid.es", blocks=[
        P("svgsuite and svgenie were taken. svgslid.es says what it does, and it was available. Bought it the same day."),
    ]),
    dict(id="2026-05-17", date="2026-05-17", time="12:34", title="A folder that makes slides", blocks=[
        P("Slides can't import an SVG. Paste one and it lands as a flat picture. The ways around it run through EMF, Google Drawings or Keynote's break-apart, once per file."),
        P("What Slides does keep is custom geometry. A .pptx shape written as DrawingML `<a:custGeom>` survives import as an editable shape. So: one `<p:sp>` per SVG path, and Slides' own importer does the rest."),
        CODE(code_label("svg_to_slides.py", "db87da0"), S_CUSTGEOM),
        P("OAuth to the Drive API was out; wrangling cloud and OAuth is a royal pain. The trigger is a folder. Drop SVGs in, a launchd job converts them, the .pptx moves to Drive Desktop's sync folder."),
        flows("Version one, end to end.",
              ("Mac", flow(("SVG", "drop folder"), ("launchd", "every 5 s"), ("svg_to_slides.py", "custGeom .pptx"), ("Drive Desktop", "syncs"), ("Slides", "opens the .pptx", "ok")))),
        P("Sequoia ignored both Folder Actions and launchd's `WatchPaths`. No error, nothing in the log. TCC also keeps launchd out of Documents, Desktop and CloudStorage. So the drop folder lives in `~/Library/Application Support`, and the job polls."),
        CODE("watch/com.user.svg-to-slides.plist &middot; <a href=\"" + GH("db87da0") + "\">db87da0</a>", S_PLIST),
        P("First session with Claude Code. The README is a man page. Seven of today's twelve commits are about the README's icon."),
        COMMITS_("db87da0", "1906099", "340f3a5"),
    ]),
]


# ------------------------------------------------------------- cadence
def cadence():
    start, end = dt.date(2026, 5, 17), dt.date(2026, 12, 10)
    n = (end - start).days + 1
    mx = max(DAYS.values())
    entry_days = {e["date"] for e in ENTRIES}
    bars, dots = [], []
    W = 4
    for i in range(n):
        d = (start + dt.timedelta(days=i)).isoformat()
        c = DAYS.get(d, 0)
        x = i * W
        if c:
            h = max(3, round(56 * (c / mx) ** 0.75))
            bars.append(f'<rect x="{x}" y="{60 - h}" width="{W - 1}" height="{h}"><title>{d}: {c} commit{"s" if c > 1 else ""}</title></rect>')
        if d in entry_days:
            dots.append(f'<a href="#{next(e["id"] for e in ENTRIES if e["date"] == d)}"><circle cx="{x + 1.5}" cy="68" r="2"><title>{d}</title></circle></a>')
    months = []
    for m in range(5, 13):
        first = dt.date(2026, m, 1 if m > 5 else 17)
        pct = (first - start).days / n * 100
        months.append(f'<span style="left:{pct:.2f}%">{first.strftime("%b")}</span>')
    total = sum(DAYS.values())
    return (f'<figure class="dl-cad"><svg viewBox="0 0 {n * W} 72" preserveAspectRatio="none" role="img" '
            f'aria-label="Commits per day from May 17 to December 10, 2026; {total} in total">'
            f'<line x1="0" y1="60.5" x2="{n * W}" y2="60.5"/>{"".join(bars)}{"".join(dots)}</svg>'
            f'<div class="months">{"".join(months)}</div>'
            f'<figcaption>{total} commits across every branch, May 17 to Dec 10. Dots mark days with an entry.</figcaption></figure>')


# ---------------------------------------------------------------- page
DEVLOG_CSS = r"""
.dlhead{max-width:760px;margin:0 auto;padding:36px 16px 0}
.dlhead h1{font-size:clamp(34px,4.4vw,48px);line-height:1.08;margin:8px 0 14px}
.dlhead .lede{margin:0 0 22px}
.dl-cad{margin:8px 0 6px}
.dl-cad svg{width:100%;height:72px;display:block;overflow:visible}
.dl-cad rect{fill:#c7ccd3} .dl-cad rect:hover{fill:var(--blue)}
.dl-cad line{stroke:var(--rule)}
.dl-cad circle{fill:var(--yellow);stroke:#b88c00;stroke-width:.6}
.dl-cad .months{position:relative;height:18px;font:600 11px var(--display);letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}
.dl-cad .months span{position:absolute;top:4px}
.dl-cad figcaption{font-size:13px;color:var(--mute);margin-top:6px}
.dl-jump{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 8px;padding:0;list-style:none}
.dl-jump a{display:inline-block;border:1px solid var(--rule);border-radius:999px;padding:4px 12px;font-size:13px;color:var(--fg);text-decoration:none}
.dl-jump a:hover{border-color:var(--mute)} .dl-jump small{color:var(--mute);margin-left:4px}
.dlog{max-width:760px;margin:0 auto;padding:0 16px 24px}
.dl-month{font:800 12px/1 var(--display);letter-spacing:.14em;text-transform:uppercase;color:var(--mute);margin:52px 0 0;padding:0 0 10px;border-bottom:1px solid var(--rule);scroll-margin-top:16px}
.dl-e{display:grid;grid-template-columns:118px minmax(0,1fr);gap:0 24px;padding:30px 0 26px;border-bottom:1px solid var(--rule);scroll-margin-top:12px}
.dl-when{font-size:13px;color:var(--mute);line-height:1.35;padding-top:5px}
.dl-when a{color:var(--fg);text-decoration:none;font-weight:600;display:block} .dl-when a:hover{text-decoration:underline}
.dl-when span{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12px}
.dl-body h3{font-size:23px;line-height:1.25;margin:0 0 12px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.dl-tag{font:700 11.5px/1 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--yellow);color:#1c1e22;border-radius:4px;padding:4px 6px;position:relative;top:-2px}
.dl-body p,.dl-body li{font-size:15.5px;line-height:1.62;margin:0 0 12px}
.dl-body ul{margin:0 0 14px;padding-left:20px}
.dl-body li{margin-bottom:6px}
.dl-body a{color:var(--blue-ink)}
.dl-body code{font:13.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#f2f3f5;border-radius:4px;padding:1px 4px;overflow-wrap:anywhere}
.dl-commits{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 0!important}
.ck{display:inline-flex;align-items:center;gap:5px;font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--fg)!important;text-decoration:none;border:1px solid var(--rule);border-radius:6px;padding:3px 8px 3px 6px;background:#fafbfc}
.ck svg{width:14px;height:14px;color:var(--mute)} .ck:hover{border-color:var(--mute);background:#fff}
.dl-code{margin:16px 0 18px;border:1px solid var(--rule);border-radius:8px;overflow:hidden;background:#f7f8fa}
.dl-code figcaption{font:12px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--mute);padding:7px 12px;border-bottom:1px solid var(--rule);background:#fff}
.dl-code figcaption a{color:var(--mute)}
.dl-code pre{margin:0;padding:12px 0;overflow-x:auto;font:12.5px/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#24292f}
.dl-code code{display:block;padding:0 14px;background:none;font:inherit;width:max-content;min-width:100%;box-sizing:border-box}
.dl-code .add{display:inline-block;width:100%;background:#e6ffec;color:#116329}
.dl-code .del{display:inline-block;width:100%;background:#ffebe9;color:#82071e}
.dl-code .co{color:#6e7781}
.dl-fig{margin:18px 0}
.dl-fig img,.dl-fig video{display:block;width:100%;height:auto;border:1px solid var(--rule);border-radius:8px;background:#fff}
.dl-fig figcaption,.dl-dt figcaption,.dl-flows figcaption,.dl-win figcaption,.dl-bars figcaption{font-size:13px;line-height:1.5;color:var(--mute);margin-top:8px}
.dl-fig figcaption a,.dl-dt figcaption a,.dl-win figcaption a{color:var(--mute)}
.dl-flows{margin:18px 0;padding:14px;border:1px solid var(--rule);border-radius:8px;background:#fff}
.frow{display:grid;grid-template-columns:86px minmax(0,1fr);gap:10px;align-items:center;padding:6px 0}
.frow+.frow{border-top:1px dashed var(--rule)}
.flab{font:700 11px var(--display);letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}
.flow{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.fn{display:inline-flex;flex-direction:column;border:1px solid #d5d9de;border-radius:7px;padding:6px 9px;background:#fafbfc;line-height:1.25}
.fn b{font:600 13.5px var(--display)} .fn small{font-size:11.5px;color:var(--mute)}
.fn code{font-size:12px!important;padding:0!important;background:none!important}
.fn.ok{border-color:#9fd89a;background:#f1fbef} .fn.bad{border-color:#f2b3ad;background:#fff3f2}
.fn.okb,.fn.badb{border-style:dashed;margin-left:6px} .fn.okb{border-color:#7cc474;background:#f1fbef} .fn.badb{border-color:#e9978f;background:#fff3f2}
.fa{color:#9aa0a6;font-size:15px}
.fnote{font-size:13px;color:var(--mute);margin:8px 0 0}
.dl-bars{margin:18px 0}
.bar{display:grid;grid-template-columns:52px minmax(0,1fr) 70px;gap:10px;align-items:center;margin:6px 0}
.bl{font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--mute)}
.bt{height:24px;background:#f2f3f5;border-radius:5px;display:flex;overflow:hidden}
.seg{height:100%;display:flex;align-items:center;padding-left:8px;font-size:12px;color:#fff;white-space:nowrap;overflow:hidden}
.seg.py{background:#6b6f76} .seg.rest{background:var(--yellow)}
.bv{font:600 13px var(--display);text-align:right}
/* DevTools */
.dl-dt{margin:18px 0}
.dt{border:1px solid #c4c7cc;border-radius:8px;overflow:hidden;min-width:0;max-width:100%;background:#fff;color:#1f1f1f;font:12px/1.4 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.dt-bar,.dt-dhead{display:flex;align-items:center;height:28px;background:#f3f6fc;border-bottom:1px solid #d3d7dd;padding:0 4px;gap:0;white-space:nowrap;overflow:hidden}
.dt-dhead{border-top:1px solid #d3d7dd;height:26px}
.dt-tab{padding:0 9px;height:100%;display:inline-flex;align-items:center;color:#474747;border-bottom:2px solid transparent;font-size:12px}
.dt-tab.on{color:#0b57d0;border-bottom-color:#0b57d0}
.dt-ic{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;color:#5f6368;font-size:12px}
.dt-ic svg{width:15px;height:15px}
.dt-sep{width:1px;height:16px;background:#d3d7dd;margin:0 4px}
.dt-grow{flex:1}
.dt-tree{font:11.5px/17px Menlo,ui-monospace,SFMono-Regular,Consolas,monospace;padding:4px 0;background:#fff}
.dt-row{padding-left:calc(var(--d)*14px + 14px);position:relative;padding-right:12px;overflow-wrap:anywhere}
.dt-row .tri{position:absolute;margin-left:-12px;width:10px;color:#727272;font-size:9px}
.dt-row.sel{background:#d3e3fd}
.dt-row.dim{opacity:.75}
.dt-row .eq{color:#727272}
.tg{color:#881280} .an{color:#994500} .av{color:#1a1aa6} .tx{color:#1f1f1f} .doc{color:#1f1f1f} .cmt{color:#236e25}
.fl{background:#f1dcf7;border-radius:2px}
.dt-crumbs{display:flex;gap:2px;overflow:hidden;white-space:nowrap;border-top:1px solid #d3d7dd;background:#fff;padding:3px 6px;font:11px Menlo,ui-monospace,monospace}
.dt-crumbs .cr{color:#881280;padding:1px 5px;border-radius:3px}
.dt-crumbs .cr.on{background:#e3e3e3}
.dt-ctools{display:flex;align-items:center;gap:8px;height:26px;padding:0 6px;border-bottom:1px solid #e3e5e8;color:#474747;font-size:11.5px;white-space:nowrap;overflow:hidden}
.dt-ctools .sel{padding:2px 4px}
.dt-ctools .flt{flex:1;max-width:260px;border:1px solid #c4c7cc;border-radius:4px;padding:2px 8px;color:#80868b;background:#fff}
.dt-console{font:11.5px/16px Menlo,ui-monospace,SFMono-Regular,Consolas,monospace;background:#fff}
.cl{display:flex;gap:6px;padding:3px 8px 3px 6px;border-bottom:1px solid #f0f0f0}
.cl .cg{width:14px;flex:none;color:#0b57d0;text-align:center}
.cl.out .cg{color:#9aa0a6;font-size:10px;line-height:16px}
.cl .cmsg{white-space:pre-wrap;overflow-wrap:anywhere;color:#1f1f1f;flex:1;min-width:0}
.cl .src{flex:none;padding-left:16px;color:#5f6368;text-decoration:underline;text-decoration-color:#c4c7cc}
.cl .s{color:#c41a16} .cl .n{color:#1a1aa6} .cl .kw{color:#aa0d91} .cl .dim{color:#80868b}
.cl.out .cmsg{color:#1f1f1f}
.cl .caret{display:inline-block;width:1px;height:14px;background:#1f1f1f;animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
/* inspector window */
.dl-win{margin:18px 0}
.win{border:1px solid #c4c7cc;border-radius:8px;overflow:hidden;background:#fff}
.win-bar{display:flex;align-items:center;gap:6px;height:26px;padding:0 10px;background:#eceef1;border-bottom:1px solid #d3d7dd;font:12px system-ui,-apple-system,sans-serif;color:#5f6368}
.win-bar i{width:10px;height:10px;border-radius:50%;background:#d0d3d8} .win-bar span{margin-left:8px}
.insp{padding:18px 20px;font:14px/1.4 -apple-system,system-ui,sans-serif;color:#1f1f1f}
.insp h4{margin:0 0 12px;font:600 18px -apple-system,system-ui,sans-serif}
.insp-box{border:3px dashed #888;border-radius:8px;padding:22px 12px;text-align:center;font-size:16px;color:#555;margin-bottom:14px}
.insp pre{background:#111;color:#0f0;padding:12px 14px;border-radius:6px;margin:0;white-space:pre-wrap;word-break:break-all;font:12px/1.5 Menlo,ui-monospace,monospace}
.dl-start{text-align:center;margin:36px 0 0;font-size:14px;color:var(--mute)}
@media (max-width:640px){
 .dl-e{grid-template-columns:minmax(0,1fr);padding:24px 0 20px}
 .dl-when{display:flex;gap:8px;align-items:baseline;padding:0 0 6px}
 .dl-when a{display:inline}
 .dl-body h3{font-size:21px}
 .frow{grid-template-columns:minmax(0,1fr);gap:6px}
 .dt-tab:nth-child(n+7){display:none}
 .bar{grid-template-columns:44px minmax(0,1fr) 60px}
 .dl-cad .months span:first-child{display:none}
}
"""


def entry_html(e):
    d = dt.date.fromisoformat(e["date"])
    when = f'<a href="#{e["id"]}">{d.strftime("%a, %b")} {d.day}</a>' + (f'<span>{e["time"]}</span>' if e.get("time") else "")
    tag_ = f' <span class="dl-tag">{e["tag"]}</span>' if e.get("tag") else ""
    body = "".join(render_block(b) for b in e["blocks"])
    return (f'<article class="dl-e" id="{e["id"]}"><div class="dl-when">{when}</div>'
            f'<div class="dl-body"><h3>{inline(e["title"])}{tag_}</h3>{body}</div></article>')


def devlog_page(ctx):
    months, cur = [], None
    counts = {}
    for e in ENTRIES:
        counts[e["date"][:7]] = counts.get(e["date"][:7], 0) + 1
    chunks = []
    for e in ENTRIES:
        m = e["date"][:7]
        if m != cur:
            cur = m
            label = dt.date.fromisoformat(m + "-01").strftime("%B %Y")
            months.append((m, label))
            chunks.append(f'<h2 class="dl-month" id="{m}">{label}</h2>')
        chunks.append(entry_html(e))
    jump = "".join(f'<li><a href="#{m}">{lab.split()[0][:3]}<small>{counts[m]}</small></a></li>' for m, lab in months)
    first = ENTRIES[-1]["id"]
    body = f"""  <div class="wrap"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; Dev log</p></div>
  <header class="dlhead">
    <div class="kick">Dev log</div>
    <h1>Building SVG to Slides</h1>
    <p class="lede">Working notes since May 17, 2026. Newest first. Commit links open the source on GitHub.</p>
    {cadence()}
    <ul class="dl-jump">{jump}</ul>
  </header>
  <div class="dlog">
{chr(10).join(chunks)}
    <p class="dl-start"><a href="#{first}">Start from the first entry</a> &middot; <a href="{REPO}">Source on GitHub</a></p>
  </div>"""
    latest = ENTRIES[0]["date"]
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": "SVG to Slides dev log", "url": C.SITE + "/devlog",
           "description": "Working notes from building SVG to Slides.", "dateModified": latest,
           "author": {"@type": "Person", "name": "Joe Gelman", "url": C.SITE + "/about"},
           "isPartOf": {"@type": "WebSite", "name": "SVG to Slides", "url": C.SITE + "/"}},
          ctx["crumbs"]([("Dev log", "/devlog")])]
    from site_pages import shell
    doc = shell(title="Dev log | SVG to Slides",
                desc="Working notes from building SVG to Slides: Slides' clipboard format, the paste target, the converter, and every release since May 2026.",
                path="/devlog", body=body, md="/devlog.md", extra_css=DEVLOG_CSS, campaign="devlog",
                ld_block=ctx["ld_block"](ld), **ctx["common"])
    md = ["# SVG to Slides dev log", "", "Working notes since May 17, 2026. Newest first.", ""]
    for e in ENTRIES:
        d = dt.date.fromisoformat(e["date"])
        stamp = d.strftime("%a, %b ") + str(d.day) + ", " + str(d.year) + (f" {e['time']}" if e.get("time") else "")
        md += [f"## {plain(e['title'])}" + (f" ({e['tag']})" if e.get("tag") else ""), "", stamp, ""]
        for b in e["blocks"]:
            t = block_md(b)
            if t:
                md += [t, ""]
    return doc, "\n".join(md)
