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

S_STROKE_KEEP = r"""
-    if (!ok) { toast('Select a shape or line to change its stroke'); return; }
-    await SB.sleep(150);
-    await sharpenSelection();
+    // Slides' menu keeps the object (its animation and link), so its corners
+    // stay as Slides draws them; Sharp corners in the toolbar changes them.
+    if (!ok) toast('Select a shape or line to change its stroke');
"""

S_PICKLE = r"""
// base::Pickle: uint32 payload size, then the payload in 4-byte-aligned fields.
export function webCustomData(entries) {
  const parts = [];
  const u32 = (n) => { const b = Buffer.alloc(4); b.writeUInt32LE(n >>> 0); parts.push(b); };
  const str16 = (s) => {
    const units = Buffer.from(String(s), 'utf16le');
    u32(units.length / 2);
    parts.push(units);
    const pad = (4 - (units.length % 4)) % 4;
    if (pad) parts.push(Buffer.alloc(pad));
  };
  const list = Object.entries(entries);
  u32(list.length);
  for (const [k, v] of list) { str16(k); str16(v); }
  const payload = Buffer.concat(parts);
  const head = Buffer.alloc(4);
  head.writeUInt32LE(payload.length);
  return Buffer.concat([head, payload]);
}
"""

S_TIES = r"""
Theme ties (import probes, Dec 11; claude/grid-guides-theme-fonts.md). Slides keeps a run tied to the master's
font only when all of these hold, else it stamps the font on the run and a theme change no longer reaches it:
- the text sits in a placeholder that exists on the slide's own layout (plain text boxes are always stamped);
- the run has an <a:rPr> (with no rPr Slides stamps every property) and no <a:latin> in it;
- the font isn't set on the layout placeholder either (that pins it to the layout).
"""

S_DRAG = r"""
  // Drags the selected object's left or right handle by dx screen pixels.
  function dragHandle(side, dx, opts = {}) {
    const h = frameHandle(side);
    if (!h || !isFinite(dx)) return false;
    const alt = !!opts.alt;
    // Every event goes to the handle itself: Slides follows the drag from
    // there, and a move sent to whatever is under an off-screen point is
    // ignored (a box made wider than the window).
    const fire = (type, x, buttons) => {
      const el = h.el;
      const o = { bubbles: true, cancelable: true, composed: true, clientX: x, clientY: h.y, button: 0, buttons, view: window, detail: 1, altKey: alt };
      el.dispatchEvent(new (type.startsWith('pointer') ? PointerEvent : MouseEvent)(type, o));
    };
    // Mouse events carry whole pixels, so the press and the release are put
    // on whole pixels and the move is what they say (a step only if it moves).
    const x0 = Math.round(h.x), x1 = x0 + Math.round(dx);
    if (x1 === x0) return true;
    fire('pointerdown', x0, 1); fire('mousedown', x0, 1);
    fire('pointermove', x1, 1); fire('mousemove', x1, 1);
    fire('pointerup', x1, 0); fire('mouseup', x1, 0);
    tick();
    return true;
  }
"""


S_SCROLL = r"""
// Slides' own scrolls are undone in the scroll event, which runs before the
// frame is painted; undone in the next rAF instead, one frame went out at
// the scrolled position and the slide jumped. Your own scrolling is left be.
document.addEventListener('scroll', (e) => {
  if (live.pin && e.target && e.target.id === 'workspace-container' && performance.now() - wheelAt > 200) holdView();
}, true);
"""

S_PLACEHOLDERS = r"""
// Placeholders in the last read: id → { kind, index }. Kind follows the
// Slides API's PlaceholderType order (1 body, 4 centered title, 12 slide
// number, 13 subtitle, 15 title…; checked live for 1, 12 and 15).
function placeholdersInLastRead() {
  const out = new Map();
  lastUnresolved.forEach((e) => {
    if (e[0] !== 3 || !Array.isArray(e[4])) return;
    const kind = getProp(e[4], 54);
    if (kind !== undefined) out.set(e[1], { kind, index: getProp(e[4], 55) || 0 });
  });
  return out;
}
"""

S_ICON_FOCUS = r"""
// The search box is built once and never leaves the page: a focused box
// that's detached, even for a moment, hands the keyboard back to Slides.
ui.clear = el('button', { class: 'ib', 'aria-label': 'Clear search', hidden: true }, sv(GL.x, 15));
ui.clear.addEventListener('click', () => { input.value = ''; S.q = ''; schedule(0); input.focus(); });
ui.sb = el('label', { class: 'sb' }, sv(GL.search, 18), input, ui.clear);
ui.top = el('div', { class: 'slot' });
ui.rest = el('div', { class: 'slot' });
node.append(ui.top, ui.sb, ui.rest);
"""

S_LINE_ART = r"""
-    return hasText && !framed ? textExtent(id) : box;
+    if (!hasText || framed) return box;
+    // Text blocks its frame's whole width across the rows it fills: an
+    // icon sitting in a title's frame is hard to click (Slides hits line
+    // art on its strokes only), and the text may grow sideways.
+    const ext = textExtent(id);
+    return ext ? { left: box.left, right: box.right, top: ext.top, bottom: ext.bottom } : null;
"""

S_HIGHLIGHT = r"""
   g.querySelectorAll('path, text, image').forEach((n) => {
+    // Slides draws a selected (or hovered) object's highlight as a path
+    // of its own, light blue with no fill: not part of the slide, or the
+    // same slide reads as two (seen live: an undo after the pen found
+    // no match and fell through to a single Slides step).
+    if (n.tagName === 'path' && !n.getAttribute('fill') && /^#8ab4f8$/i.test(n.getAttribute('stroke') || '')) return;
"""

S_RAIL = r"""
// Insert is the front door: what people arrive with (an icon, a logo,
// their own SVG) sits beside the logo, then the two ways to make
// something new, then editing, Layers and the tool search.
rk = RK.mountRail(root, [
  [{ act: 'toggleRail', tip: 'Hide the toolbar', key: SB.SHORTCUT_LABEL.toggleRail, cls: 'keep logo', node: logoNode() },
    { act: 'icons', tip: 'Insert: icons, logos or your own SVG', key: SB.SHORTCUT_LABEL.icons },
    { act: 'textNew', tip: 'New text box (click for auto width, drag for a fixed size)', key: SB.SHORTCUT_LABEL.textNew },
    { act: 'pen', tip: 'Pen: draw a shape anywhere', key: SB.SHORTCUT_LABEL.pen },
    { act: 'edit', tip: 'Edit Shape (double-click a shape)' }, { act: 'layers', tip: 'Layers panel', key: SB.SHORTCUT_LABEL.layers },
    { act: 'palette', tip: 'Find a tool', key: SB.SHORTCUT_LABEL.palette }],
"""

S_ICON_FETCH = r"""
// The icon finder's searches (icon-finder.js): public svgslid.es API, no
// cookies; only its /api/icons/ paths.
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || typeof msg.icons !== 'string' || !/^\/api\/icons\/[\w\-/?=&%.,+:]*$/.test(msg.icons)) return undefined;
  fetch('https://svgslid.es' + msg.icons, { credentials: 'omit' })
"""

S_MANIFEST_143 = r"""
-  "version": "1.4.2",
-  "description": "Import, edit, combine and draw vector graphics natively in Google Slides™.",
+  "version": "1.4.3",
+  "description": "Search icons, bring in SVGs, and draw, edit and combine vector shapes natively in Google Slides™.",
"""

def code_label(path, h):
    return f'{path} &middot; <a href="{GH(h)}">{h}</a>'


# ------------------------------------------------------------- entries
ENTRIES = [
    dict(id="2026-12-21", date="2026-12-21", title="93% in two days", tag="1.4.3", blocks=[
        P("[Last time](#2026-12-19), 1.4.3 was packaged and the site was ready. The store was still on 1.4.2."),
        P("Not anymore. 1.4.3 rolled out on Dec 21."),
        P("158 of 260 daily users had it on day one. By Dec 23, 228 of 245."),
        P("93%. In two days."),
        P("So the icon finder and text boxes that fit are out there now."),
    ]),
    dict(id="2026-12-19", date="2026-12-19", time="13:33", title="1.4.3, for real", tag="1.4.3", blocks=[
        P("Last time, [1.4.3 lasted eleven minutes](#2026-12-10-1834). This one sticks."),
        P("Some news first. 1.4.2 went live in the store on Dec 11. The site had it a day early, so that's fixed."),
        P("1.4.3 carries everything since: the [icon finder](#2026-12-12-1805), [text boxes that fit](#2026-12-12), the [six-round review](#2026-12-13) and [the new toolbar head](#2026-12-13-0205)."),
        P("So the store summary needed a rewrite. Icons go first now."),
        CODE(code_label("extension/manifest.json", "62bb8e9"), S_MANIFEST_143, diff=True),
        P("The What's new card is back on, with `ANNOUNCE = '1.4.3'`. Three bullets: icons, text boxes that fit, one color everywhere. Plus a heads-up that Commands is now Find a tool."),
        P("Zipped: 498 KB, up from 436. 21 files."),
        P("Permissions: `storage`, and the content script on Slides pages. No `host_permissions`. No `eval` or `new Function` anywhere."),
        P("One wrinkle. The store counts that content script's URL pattern as host access. So the Privacy practices tab still wants a host permission justification. Now it mentions the icon search, too."),
        P("Then, the order of things. The site goes first, so the live privacy policy describes 1.4.3 when I submit."),
        P("Merged. The policy lists what 1.4.3 stores, effective Dec 19. There's a [changelog](/docs/release-notes/1-4-3), plus new guide pages for the [icon finder](/docs/icon-finder) and [text boxes](/docs/text-boxes)."),
        P("The docs call 1.4.3 the newest version. Not in the store yet, though."),
        P("The changelog owns up to its limits:"),
        UL("Icon search needs svgslid.es. A word the server hasn't seen lately can take a few seconds.",
           "Swapping and restyling icons works on the current slide.",
           "Which icons the finder placed is remembered on this computer. Another computer, or a reinstall, starts without them.",
           "Line spacing, letter spacing, anchor and case go through Slides' Format menu. The extension reads that menu in English only."),
        P("The checks (run, text, icons, drag, join, bridge exports, fakebold, caret undo): zero failures."),
        P("One draft PR waits for the listing to show 1.4.3. Then the docs drop &ldquo;not in the store yet.&rdquo;"),
        COMMITS_("62bb8e9", "25a2355", "54db7b3"),
    ]),
    dict(id="2026-12-13-0228", date="2026-12-13", time="02:28", title="Data, not code", blocks=[
        P("A loose end from [the icon finder](#2026-12-12-1805). It's a new network call, so the privacy policy needed a line before it ships."),
        P("Until now, the docs said the extension makes one kind of request. Turn text into shapes downloads its font from Google Fonts."),
        P("Now there's a second. The icon finder sends the words you type, and the set and style you pick, to svgslid.es. No cookies. Nothing from your presentation."),
        P("The policy says what the server sees, too. Cloud Run's standard request log keeps the address, which includes those words, plus your IP and the time. The searches aren't kept anywhere else."),
        P("Then the store review."),
        P("New permissions? None. Still just `storage`."),
        P("The search runs in the service worker, and the API already answers any origin with `Access-Control-Allow-Origin: *`. So no host permission. And the worker only fetches `/api/icons/` paths."),
        CODE(code_label("extension/background.js", "bb56001"), S_ICON_FETCH),
        P("Remote code? Also no. What comes back is SVG data. Previews draw as plain images, and placing converts it to shapes in your browser."),
        P("Data, not code."),
        COMMITS_("0f2aa09"),
    ]),
    dict(id="2026-12-13-0205", date="2026-12-13", time="02:05", title="The front door", blocks=[
        P("The [review](#2026-12-13) came with a list of bigger changes. I said make them all. Except the shortcuts."),
        P("First, the head of the toolbar. It's the same in every context now: the logo, Insert, New text box, Pen, Edit Shape, Layers, Find a tool."),
        P("Insert is the front door. What people arrive with (an icon, a logo, their own SVG) sits right next to the logo. Then the two ways to make something new. Then editing."),
        CODE(code_label("extension/shape-tools.js", "6d4dfaa"), S_RAIL),
        P("Text boxes carried the three resizing modes and padding twice. Once on the rail, once in the pill."),
        P("Now it's one button. It wears the box's resizing mode as its icon and opens the pill, which holds all of it."),
        P("Color gets one door too. Select shapes that share a solid color, open Fill or Stroke, and pick where it changes: Selection, This slide or All slides."),
        P("Past the selection it's solid only, and the button reads Replace. Same engine as Replace a color, started from what you've got selected."),
        P("Stroke position, corners and ends share one flyout. Rarely needed, so one button."),
        P("And some renames:"),
        UL("Commands is now Find a tool, with a magnifier.",
           "Outline stroke is Turn stroke into shape.",
           "Outline text is Turn text into shapes.",
           "Restore outlined text is Turn shapes back into text."),
        P("The old words still find them. The docs for the renames wait for the release."),
        COMMITS_("6d4dfaa"),
    ]),
    dict(id="2026-12-13", date="2026-12-13", time="00:20", title="Light blue, no fill", blocks=[
        P("Just before midnight, the whole product got the same treatment. Six rounds this time."),
        P("Round one gave graphics one door. Paste SVG code into the icon palette's search box, or drop .svg files on it. It lands clear of everything else, 2 inches on the long side."),
        P("A logo, not a wallpaper."),
        P("And the Commands palette learned Slides' words. &ldquo;Border&rdquo; finds the stroke tools. &ldquo;Crop&rdquo; finds Mask. It matches word starts, so &ldquo;line&rdquo; finds Line height, not every Outline command."),
        P("Round two: ⌘Z pressed while a change was still running got lost. Or it undid the step before."),
        P("Two reasons. While a change runs, Slides' menus hold the keyboard in the page. So ⌘Z skipped my handler in the text iframe, and Slides undid whatever came before."),
        P("And Slides writes the last step into its history a beat after the change ends. An undo 0.3 s after Thicker stroke just vanished."),
        P("Now it's queued, and sent 350 ms after the change ends."),
        P("Paragraph alignment goes through Slides' own keys now, ⌘⇧L, E, R and J. Those work in any interface language. The menus I walk only know English, and now they say so."),
        P("Round three is the good one."),
        P("My one-step undo works by fingerprint. Hash the slide: every path, text and image. To undo, press Slides' undo until the slide matches again."),
        P("After the pen, an undo found no match. It fell through to a single Slides step. Do that after a combine and the originals are gone."),
        P("So, what gives?"),
        P("The selection. Slides draws a selected or hovered object's highlight as a path of its own. Light blue, no fill. Right in among the real shapes."),
        P("Select something and the same slide hashes as two."),
        CODE(code_label("extension/slides-bridge.js", "c509829"), S_HIGHLIGHT, diff=True),
        P("Rounds four to six were mostly undo, too."),
        P("A new text box, its typing and its fit are one step now. ⌘Z takes the whole box away. ⌘⇧Z brings it back, fitted."),
        P("The size field and the spacing dialogs each make a Slides step. Uncounted, one ⌘Z undid only the fit, and 4 pt spacing wrapped in the old width."),
        P("And one more fingerprint gotcha. Click into an empty placeholder and Slides hides its prompt. Nothing else changed, but the slide stopped matching. So the walk pressed every counted step, and undid earlier work along with it."),
        P("Now the box with the caret sits out of every comparison."),
        P("Also from the six rounds:"),
        UL("The pen draws over pictures and text. That's how you draw a mask over a photo, so it can't say no there.",
           "The text tool edits only when you click the words. The empty part of a box gets a new box, like Figma.",
           "The rail's top stays put. Its first buttons don't move when the selection changes.",
           "With a picture selected, Union, Subtract, Intersect and Exclude step back. Mask is the one that applies.",
           "Layers says &ldquo;Masked image,&rdquo; and &ldquo;Empty&rdquo; for an empty placeholder. A closed pen shape is a Shape, not a Line."),
        COMMITS_("d1eb7f1", "027fd66", "e85d55f", "c509829", "cb0c5cf", "844168a", "451684f"),
    ]),
    dict(id="2026-12-12-2228", date="2026-12-12", time="22:28", title="Swords, plural", blocks=[
        P("Same loop as [this afternoon](#2026-12-12-1528), now on the icon finder. Three rounds of usability tests on my installed build."),
        P("One difference. Last time, Claude couldn't load a new build. This time each fix went straight into the build's folder and reloaded through a dev hook. So every fix got checked live."),
        P("Round one opened with a bad one."),
        P("Place an icon and it stays selected. Fine. But any click in the palette, even in the search box, turned on Replace. So the next pick swapped out the icon you just placed."),
        P("A rune sword became &ldquo;swords.&rdquo;"),
        P("Now the finder remembers what it just placed. Replace starts only when you select a placed icon yourself, on the slide."),
        P("The other bad one: results for the last word stayed up while a slow search ran. Type &ldquo;star&rdquo; and the sword tiles sat there. Enter picked from them."),
        P("That took two rounds. First, the deck's own set draws the moment its query returns. Spot illustrations, the slow query, fill in after. Then old results dim and stop taking clicks as soon as you type, until the new ones land."),
        P("Faster, too. A word's own hits had been waiting on its related-word searches. Now they draw first. About half a second for most words."),
        P("&ldquo;Calendar&rdquo; still took 3.5. A cold query on the server."),
        P("Then a Slides quirk."),
        P("An icon placed in a title's frame, beside the text, couldn't be selected by clicking its middle. The click went to the title."),
        P("Turns out Slides hits line art on its strokes only. Click between the strokes and you're clicking whatever's underneath."),
        P("So text now claims its frame's whole width, across the rows it fills. No more icons in a title's band."),
        CODE(code_label("extension/icon-finder.js", "46ba7c8"), S_LINE_ART, diff=True),
        P("Typing in a bullet? The icon goes level with that line, just right of the box's longest line. One per bullet, and they line up."),
        P("The small stuff:"),
        UL("⌥2 in the search box typed &ldquo;star2.&rdquo; Or ™, on a Mac. Now it closes the palette.",
           "Layers called icons &ldquo;Shape&rdquo; and &ldquo;Group of 2.&rdquo; Now they go by name.",
           "&ldquo;Phone&rdquo; showed six skin tones of the same hand. One of each now.",
           "Picking a color moved it to the front of the swatch row, so the row shifted under the pointer. The order's fixed now."),
        P("Round three was about saying so. Search &ldquo;zebra&rdquo; and it tells you Lucide has none. Other sets below."),
        P("Still open: over empty canvas, an outline icon only selects on its strokes. An invisible hit area would fix that. But recoloring would paint it."),
        COMMITS_("31151e6", "46ba7c8", "d593ab3"),
    ]),
    dict(id="2026-12-12-1805", date="2026-12-12", time="18:05", title="Clip art, with finesse", blocks=[
        P("Now for the big one. An icon finder, right inside Slides."),
        P("Think clip art in early PowerPoint. Just with a lot more elegance and style."),
        P("It's a floating palette. ⌥2 opens it, the same key as Figma's Assets. It stays open while you place one icon after another."),
        P("Eight house sets up front: Lucide, Phosphor, Tabler, Material Symbols, Heroicons, Iconoir, Remix and Fluent. Spot illustrations in full color, from Fluent Emoji Flat. Below that, matches from every set. All 257."),
        P("Remember [&ldquo;scale&rdquo;](#2026-12-10-1922) returning weighing scales? Here, concept words like &ldquo;growth&rdquo; and &ldquo;team&rdquo; go through a synonym table, searched in parallel."),
        P("Searches go to the live svgslid.es API through the extension's service worker. Query text only. No cookies."),
        P("It reads the deck, too. Every icon it places gets tagged. The deck's style is whatever most of those icons still in the deck use: set, weight, color. New icons match it."),
        P("And it picks the spot. Above the selected text box, like an icon over a heading. No room? To its left. Just placed one? The next spot to its right. Otherwise, the open space nearest the middle. Text boxes count by their text, not their frame."),
        P("Select a placed icon and pick another to swap it. This one, or all of them on the slide."),
        P("Then the bug. After every letter I typed, the search box lost focus."),
        P("Each render rebuilt the whole palette. For a moment, the focused box wasn't on the page. Slides took the keyboard right back."),
        P("Now the box is built once and never moves. Only what's above and below it gets replaced."),
        CODE(code_label("extension/icon-finder.js", "f982699"), S_ICON_FOCUS),
        P("Still to do: first results on a cold word take about 3 to 4 seconds. And it's a new network call, so the store's privacy disclosure needs a line before this ships."),
        COMMITS_("bb56001", "84145a5", "f982699"),
    ]),
    dict(id="2026-12-12-1528", date="2026-12-12", time="15:28", title="Repeat 3x", blocks=[
        P("Afternoon: the rail, from the design canvas."),
        P("It changes with the selection now. A fixed core stays put: the toggle, Layers, Edit Shape, Pen, Commands. The rest follows what you've got selected. Nothing, text, one shape, several."),
        P("The rule: show what applies. Hide only what can't."),
        P("Select a text box and a pill sits above it. Size, line height, letter spacing, padding, alignment, anchor, case, fit."),
        P("Every value goes through Slides' own controls, with the menus hidden. So each change is one undo step."),
        P("Two gotchas. Setting the anchor turns Slides' resize-to-fit off, so the pill puts it back. And Capitalization doesn't style the text. It rewrites the letters. ⌘Z is the only way back."),
        P("Test 7 had a gotcha of its own. Every pill change except size said &ldquo;Something went wrong.&rdquo;"),
        P("The pill called `SB.pressNode`. The real bridge doesn't export it. The injected test copy did, and the mock never runs that path."),
        P("Now a test checks that every `SB.*` call is a name the bridge actually exports."),
        P("Then the style tab."),
        P("Slides' named styles are placeholders. Title, body, subtitle. The only place a box says it's one is the `unresolved` list in the copy payload: prop `54` is the kind, `55` the index."),
        CODE(code_label("extension/slides-bridge.js", "65f93ee"), S_PLACEHOLDERS),
        P("Add the layout name, read from Slides' layout menu out of sight, and you get a role. Title on Title and body is &ldquo;Slide title.&rdquo; Title on Big number is &ldquo;Big number.&rdquo;"),
        P("A small blue tab on the box shows it. Its menu resets the box to its style, or opens the style in the theme builder."),
        P("Then I set up a loop for Claude: run a battery of usability tests on the installed build, write up findings, build the fixes. Repeat 3x."),
        P("Round one's fixes landed at 17:04. Round three's at 17:29."),
        P("20 findings in three rounds. One was a regression from round one's own fixes. Naturally."),
        P("The best: line height and letter spacing failed on first use after a page load, then worked. Likely culprit? Slides builds the Format submenu the first time it opens, and that ran past the 800 ms wait. Now the walk retries at 900 ms, then 1,600."),
        UL("The anchor fix only covered grow. A title's shrink-on-overflow still got switched off. Now each box gets back whatever fit it had.",
           "The weight field said 0 for a text box border (`18` = 1, `22` = 762). It's read from the data now.",
           "Escape that closed the Commands palette also cleared Slides' selection. Now the selection comes back.",
           "Scrubbing the size showed nothing until you let go. Now the text scales live, and the preview comes off before Slides redraws."),
        P("One catch. Claude can't load a new build: `chrome://extensions` is off limits to it. So all three rounds ran live on test 12. Later fixes were checked in the mock, plus live probes of the Slides behavior each one leans on."),
        P("Test 15 is waiting for me to load it."),
        COMMITS_("0487aec", "82b29da", "5fcd44a", "65f93ee", "d85dd0b", "c8c481b", "803fb29", "8344738", "71c6246"),
    ]),
    dict(id="2026-12-12", date="2026-12-12", time="11:00", title="Pasting nothing", blocks=[
        P("The text boxes were fast now. Something about them still felt a bit unintuitive."),
        P("So, back to Figma. I think they nail this."),
        P("In Figma, a click makes a box that grows as you type. A drag makes a box of exactly that size. A click on existing text edits it. The text tool does all three now."),
        P("First snag: a new box should start empty. Slides won't take an empty paste. Nothing gets selected. And a line break pastes as two lines."),
        P("So the new box gets one zero-width space. Enter selects it. Backspace deletes it. Empty box, caret in place, still in Slides' 18 pt text style."),
        P("Leave it empty and it's deleted. Like Figma."),
        P("Next, clicking off. While you type, the box is 10 inches wide underneath. Click anywhere inside that hidden frame and Slides keeps the click in the box."),
        P("So four invisible divs surround the text while you type. Click one and editing ends, the box gets fitted, and the click is replayed at the same spot. It lands on whatever's under it."),
        P("The handles got jobs too. Drag a side handle on an auto-width box and it becomes auto height. Double-click a side handle to fit the width. Top or bottom, auto height."),
        P("Slides does nothing on a handle double-click. So now it does something."),
        P("Two smaller finds."),
        P("Slides scrolls the view to show a wide frame. I'd been scrolling back on the next animation frame. One frame still went out scrolled, and the slide jumped. Undo it in the `scroll` event instead. That runs before paint."),
        CODE(code_label("extension/shape-tools.js", "7984424"), S_SCROLL),
        P("And Slides ignores a drag under about 3 px. Snap to guides pulls an edge onto nearby objects, too. So a box fitted 1.4 px short of its text wrapped &ldquo;Click off / test&rdquo; onto two lines, and every 1 or 2 px nudge did nothing."),
        P("Now drags under 8 px go 12 px out and come back. If a nudge leaves the width alone, the next step is 4 px, then 8. Past the guide."),
        P("Typing, then clicking off: fitted in 59 to 91 ms. No scroll."),
        COMMITS_("7984424"),
    ]),
    dict(id="2026-12-11-1231", date="2026-12-11", time="12:31", title="Grab the handle", blocks=[
        P("I wanted Figma's text boxes in Slides. No padding. Auto width, auto height or fixed, one click apart."),
        P("Slides already does auto height. That's Resize shape to fit text: prop `165` set to 2."),
        P("Auto width? Not a thing. The prop right after it, `166`, is always 1. Paste a 0 and Slides puts the 1 back. There's no &ldquo;don't wrap.&rdquo;"),
        P("So auto width gets measured."),
        P("Version one went through Slides' own Format options sheet, driven unseen, so the box stays the same object. Same id, animation and link. Widen it to 30 inches, measure the longest line, set that width."),
        P("Then I tried it in my Work account. Every box collapsed to one character."),
        P("Format options shows sizes in the account's unit. That account shows pixels. So the 30 inches went in as 30 px, and the result as 0.3 px."),
        P("Now the unit comes from the box itself: its frame width over whatever the Width field says."),
        P("Same afternoon: one ⌘Z after Auto width undid my own work too. The tool counted 6 undo steps where Slides made 3. A field set to the value it already has isn't a step."),
        P("And every fit took seconds."),
        P("22:17. New plan: grab Slides' own resize handle."),
        P("A synthetic drag on a side handle resizes just like a real one. One undo step, and the height refits. The trick is sending every event to the handle path itself."),
        CODE(code_label("extension/slides-bridge.js", "4b1c03c"), S_DRAG),
        P("A fit takes 10 to 100 ms now."),
        P("Left-aligned text drags the right handle. Right-aligned, the left. Centered holds Alt, which resizes from the center."),
        P("Alignment comes from Slides' data, prop `12` on each paragraph's end mark. A box that hugs its text has no slack left to show it."),
        P("While you type, the box sits 10 inches wide underneath, hidden, so nothing wraps. An outline hugs the text every frame. One fit when you stop."),
        P("22:44. No more flashes to full width."),
        P("Slides' selection frame kept showing up around the wide box for a moment. When editing ended, while re-editing, and as a new box was pasted. I'd been hiding it with an inline style every frame. One redraw undid that."),
        P("Now a single stylesheet rule goes up before the box goes wide and comes down after the fit."),
        P("Not in a store build yet. ⌥⇧T drops in a new box. ⌥⇧R cycles auto width, auto height and fixed."),
        COMMITS_("3379334", "2fa01a8", "466a91d", "4b1c03c", "c456126"),
    ]),
    dict(id="2026-12-11-0452", date="2026-12-11", time="04:52", title="86 for 86", blocks=[
        P("New on the MCP server: `build_deck`. Slide content and a theme go in. A Google Slides deck comes out."),
        P("The theme can come from a website. `infer_theme` reads its stylesheets and matches its fonts to Google Fonts."),
        P("The deck itself is a PowerPoint file that Slides converts on import. So first, a probe. One deck with everything a builder might put in a file. Import it. See what survives."),
        P("Most of it does. Theme colors. Theme fonts. Google Fonts by name. Even `Family SemiBold`, which comes back as weight 600."),
        P("Some doesn't. Native charts turn into pictures. Shrink-on-overflow is ignored. And TEXT2 and BACKGROUND2 come back swapped."),
        P("So the builder fits the text itself, with the real font files. Its line breaks were checked against Slides' own PDF export of the probe."),
        P("06:49. Fixes from the first live deck: &ldquo;Release notes people actually read,&rdquo; themed from linear.app."),
        P("A 35 pt title filled 98% of its box. The fit predicted a wrap. Slides kept it on one line. So everything under it sat 40 pt low, and the bullets dropped to 14 pt."),
        P("Fix: GPOS pair kerning in the measurement, and a 1% safety margin instead of 1.5%. Inter now lands within 0.1% of Google's own PDF."),
        P("07:26. My presentation-reasoning skill joins the flow. Material becomes an argument before it becomes slides. Gates a machine can check get checked. Anything it can't judge reads `not_verified`. Never pass."),
        P("10:44. A grid module, after Brockmann and Vignelli. 14 library layouts, structure only. And unslop: a catalog of the tells that make a deck read as machine-made."),
        P("Then I went through the test decks. Three notes. The grid should be Slides' own guides, not a group of shapes. Changing the theme font should change every slide. And unslop wasn't being respected."),
        P("The fonts first. 855 text runs had a font name written right into them. Only the titles were placeholders."),
        P("So, what gives? Four more import probes, read back through the Slides API. Turns out Slides stamps the font onto a run on import. Unless all of this holds:"),
        CODE(code_label("deck/pptx_out.py", "6a0a045"), S_TIES),
        P("12:03. Every text element is a placeholder now, on a layout made for its slide. Runs carry size, color and bold. The font lives once, on the master."),
        P("Read back: 86 of 86 runs inherit. Swap the master's fonts and every character moves."),
        P("Except 11 bullet dots. Slides stamps those whatever you write."),
        P("The grid became real guides. `p15:sldGuideLst`, in eighths of a point. Slides imports it and exports it unchanged."),
        P("Bonus find: python-pptx's default template carries two center guides. Every deck so far had them. By accident."),
        P("And unslop? It only read the input text. So it missed an ALL CAPS section label on every slide, and a 41 pt key question under a 27 pt title. Now it reads what's drawn."),
        COMMITS_("02e1629", "ae86066", "a8872ba", "68501af", "773e92a", "50d41f2", "6a0a045"),
    ]),
    dict(id="2026-12-11", date="2026-12-11", time="02:13", title="One rocket. One license.", blocks=[
        P("Until tonight, every MCP paste had been checked in Chrome on Linux. Matching bytes, pasting into a test page. Never a real deck."),
        P("Then, on my Mac: `node bin/svgslides-mcp.js copy lucide:rocket`. Click a slide in a real Google Slides deck. ⌘V."),
        P("A rocket. As a shape."),
        P("First paste into real Slides from any MCP path."),
        P("Next, the package needed a license."),
        P("The repo is on [PolyForm Strict](#2026-11-16). Noncommercial only. And most deck work is commercial."),
        P("So `svgslides-mcp` gets its own: [PolyForm Shield 1.0.0](https://polyformproject.org/licenses/shield/1.0.0/). Any use, including at work. Just not to compete with SVG to Slides."),
        P("The repo stays Strict."),
        P("The package also ships the MIT notices for Paper.js and paperjs-offset. Both ride along inside `geo-ops.js`."),
        COMMITS_("ec2e82c"),
    ]),
    dict(id="2026-12-10-1922", date="2026-12-10", time="19:22", title="A pickle on the clipboard", blocks=[
        P("Next up: an MCP server. So an AI assistant can find icons and hand them to Slides."),
        P("One snag. Slides can't import SVG, and its API only draws preset shapes. Everything here goes through the clipboard."),
        P("And a server doesn't have your clipboard."),
        P("So there are two servers."),
        P("The remote one lives at [/mcp](/mcp). It searches the [icon library](/icons) and hands back a Copy for Slides link. One click on that page converts and writes Slides' format. Any SVG markup rides in the link's `#fragment`, which never reaches the server."),
        P("The local one runs on your own computer. That one has your clipboard."),
        P("Here's the trick. When a page copies a type of its own, Chrome packs every custom type into one system clipboard item, a `base::Pickle`. On paste, Chrome unpacks it back into the page."),
        P("So writing that item yourself is the same as the page having copied it."),
        CODE(code_label("mcp/src/clipboard.js", "e5927d5"), S_PICKLE),
        P("Byte for byte the same as Chrome 158's own copy. All 180 bytes."),
        P("On a Mac it goes through `NSPasteboard`. On Windows, PowerShell. On Linux, `wl-copy` or `xclip`."),
        P("The converter came along too. The site's own `svg-convert.js`, running in Node, with linkedom standing in for the DOM."),
        P("652 SVGs, Node against Chrome: identical on Node 24 and 25. Node 22 is off by a hair on 55 of them. Older V8 math in Paper.js boolean ops."),
        P("21:00. Inline previews."),
        P("Hosts that support MCP Apps now draw an icon grid right under the tool call. Swatches, S/M/L, a Copy for Slides button."),
        P("The icon bodies ride in the result's `_meta`, so they stay out of the model's context."),
        P("First live test, from my phone, in Claude:"),
        P("&ldquo;Find 6 outline icons for speed, security, support, savings, scale, sync.&rdquo;"),
        P("Scale came back as weighing scales. Speed: trains, boats, a speed camera."),
        P("Literal search. Classic."),
        P("Searching for objects, all in one set, did it. Lucide's gauge, shield-check, headset, piggy-bank, trending-up and refresh-cw."),
        COMMITS_("e5927d5", "066e39f"),
    ]),
    dict(id="2026-12-10-1834", date="2026-12-10", time="18:34", title="Eleven minutes of 1.4.3", tag="1.4.2", blocks=[
        P("18:23. The release build becomes 1.4.3."),
        P("18:34. Back to 1.4.2."),
        P("The drag test had been running as 1.4.2. But that build never went up to the store. So the number was still free, and the store goes straight from 1.4.1 to 1.4.2."),
        P("In it: windows you can drag out of the way, sharp stroke corners, and square corners on outlined fake-bold text. All from [earlier this evening](#2026-12-10)."),
        P("Two minutes later, one more change."),
        P("The toolbar's Stroke on / off goes through Slides' own stroke menu. In the dev build, it then re-pasted the shape to sharpen its corners."),
        P("But a re-paste replaces the object. Its animation and link get lost."),
        P("So now Stroke on / off leaves the object alone. Corners stay as Slides draws them. Want them sharp? That's the Stroke corners and ends flyout."),
        CODE(code_label("extension/shape-tools.js", "697e6f5"), S_STROKE_KEEP, diff=True),
        P("The What's new card got a bump too. `ANNOUNCE = '1.4.2'`, so anyone updating from an earlier version sees it once."),
        P("Zipped: 436 KB. Still just the `storage` permission."),
        COMMITS_("e8de5ac", "8b12757", "697e6f5"),
    ]),
    dict(id="2026-12-10", date="2026-12-10", time="17:55", title="The secret life of prop 23", blocks=[
        P("Ever notice the corners on a Slides outline are a little bit round?"),
        P("Zoom way in on any bordered rectangle. Even one of Slides' own. Soft corners."),
        P("There's no menu for it, so I figured that's just how Slides is. Turns out the shape data has a slot for it. Slides just never gives you a button."),
        P("So I went poking. Prop `23` is the join: 0 miter, 1 round, 2 bevel. `21` is the miter limit. `24` is the cap: 0 flat, 1 round, 2 square. Leave them unset and you get round joins, a miter limit of 8, and flat ends."),
        P("Best part: the canvas writes all three right onto the path. So DevTools tells you exactly what a payload did."),
        DT_JOIN,
        P("Now here's the kicker."),
        P("Every unstroked shape this extension has pasted since [July 16](#2026-07-16-0042) carries `18,0,23,0`. I'd been reading that pair as &ldquo;no stroke.&rdquo; So whenever a stroke went on, 23 got tossed."),
        P("23 was the join. The whole time. 🤦"),
        CODE(code_label("extension/slides-bridge.js", "b12b2ef"), S_JOIN, diff=True),
        P("Now anything the extension strokes gets a sharp miter join, unless the shape already has one. And a new Stroke corners and ends flyout sets joins and caps on any shape. Slides' own included."),
        P("Lesson learned the hard way: don't guess prop keys on a deck you care about. One batch of guesses (26, 29, 50 and up) threw my scratch deck into &ldquo;Can't sync your changes.&rdquo; The only way out was Revert changes."),
        P("Throwaway copy. A few keys at a time. Watch the sync banner."),
        P("Same evening, same bug, different outfit. Outlined bold Anton had soft corners too. Anton has no bold face, so Chrome fakes one by fattening each letter with miter joins, limit 4. Outline text was fattening them with round joins. Now it lands on the exact same pixels Chrome does."),
        P("Oh, and every extension window can be dragged out of the way now. Alt-drag from anywhere. Double-click to send it home."),
        COMMITS_("b12b2ef", "635e098", "5ab3d2c"),
    ]),
    dict(id="2026-12-08", date="2026-12-08", time="19:23", title="Same trick, new house", blocks=[
        P("Started the day counting icons. Open-license sets only."),
        P("About 556,000 of them, and 95% convert cleanly. 549,000 are now on [/icons](/icons), searchable, and every one copies straight into Slides."),
        P("Then, a Figma plugin."),
        P("Here's the funny part. Figma's plugin panels don't get `navigator.clipboard`. Which puts me right back where the extension was in July: convert ahead of time, then write the clipboard inside the click, with a copy event and `execCommand`."),
        CODE(code_label("figma-plugin/src/ui.html", "3a3e8fd"), S_FIGMA),
        P("Five months later, same trick. Still works."),
        P("Actual size maps 1 px to 0.75 pt and shrinks to fit. Zero network access."),
        COMMITS_("9736a7e", "ee423a9", "3a3e8fd"),
    ]),
    dict(id="2026-12-07", date="2026-12-07", time="21:26", title="Asking nicely (twice, max)", tag="1.4.1", blocks=[
        P("Ratings matter. Nagging doesn't."),
        P("So 1.4.1 only asks for a Chrome Web Store rating after 5 confirmed inserts and 3 days. Twice at most. Never on top of the What's new card."),
        P("The counts live in `chrome.storage.local`. Nothing gets sent unless you click a link."),
        P("Uninstall, and you land on a short feedback page with your version in the URL. No new permissions."),
        COMMITS_("e8daa46"),
    ]),
    dict(id="2026-11-22", date="2026-11-22", time="12:14", title="Six builds before lunch", tag="1.4", blocks=[
        P("1.4.0 dev at 09:49. 1.4.5 at 12:14."),
        P("In between: a color picker, a gradient builder, Replace a color across the whole deck, live previews, and masks that keep their shape."),
        P("Gradients came first, decoded live in a real deck. One gotcha: stops have to start at 0 and end at 1. Otherwise Slides quietly drops prop 61. No error. Nothing."),
        CODE("decoded, Nov 22", S_PROPS),
        P("Live preview only works because of how Slides draws a shape."),
        P("Every object gets two paths. The one you see. And right behind it, a hit area with both opacities at 0."),
        P("Repaint the visible one and the slide changes instantly. Until Slides redraws it, anyway."),
        DT_SHAPE_PATHS,
        P("1.4.3 felt slow. Here's why."),
        P("The frozen copy of the slide (the thing that hides every in-between step) was also eating the extension's own clicks. Every selection fell back to tabbing through the slide. Anything inside a group? Unreachable."),
        P("1.4.4 made it click-through."),
        P("Also built myself a shortcut. Chrome doesn't re-read an unpacked content script when you reload the tab. So the page asks the background worker to reload the whole extension. Store installs have an `update_url`, so they ignore it."),
        CODE(code_label("extension/background.js", "50e8d4f"), S_RELOAD),
        DT_DEV_RELOAD,
        P("No more trips to chrome://extensions."),
        COMMITS_("096f52f", "2803139", "6789b0d", "3086f3e", "50e8d4f", "c35db9f"),
    ]),
    dict(id="2026-11-21", date="2026-11-21", time="22:03", title="Zero for 600", tag="1.3.1", blocks=[
        P("Lucide. Feather. Heroicons outline. Tabler outline."),
        P("Some of the most popular icon sets out there. And 1.3.0 couldn't paste a single one."),
        P("Sampled 200 from each. Zero converted."),
        P("So, what gives? They all set `stroke` once, on the root `<svg>`, and let every path inherit it. 1.3.0 didn't inherit."),
        P("1.3.1 does. Plus `stroke-width`, `<style>` class rules from Illustrator exports, `hsl()`, `currentColor` through `color`, and `<use>`. Strokes now become ribbons merged into one outline, with real round caps and joins."),
        P("Bonus weirdness: minified sets write arc flags with no separators. `a2 2 0 012 2`. That parses now too."),
        P("Final score, 150 icons from each set: 599 of 600 match their source. About 25 ms an icon."),
        P("Not bad for a Saturday night."),
        COMMITS_("c25e064", "036b112"),
    ]),
    dict(id="2026-11-20", date="2026-11-20", time="06:58", title="1.3.0, submitted", tag="1.3.0", blocks=[
        P("Sent 1.3.0 to the Chrome Web Store this morning."),
        P("Toolbar. Pen. Masks. Combine. Align. Layers. Outline stroke and text. Command palette. All of it running on Slides pages plus `storage`. That's it."),
        P("Shipped [/docs](/docs) the same morning. 57 pages, laid out like a 1990s Microsoft manual. Because why not."),
        COMMITS_("cd54d3e", "779550d"),
    ]),
    dict(id="2026-11-19-2213", date="2026-11-19", time="22:13", title="Losing 13.8 MB", blocks=[
        P("The extension weighed 14.9 MB."),
        P("13.8 MB of that was Pyodide. A whole Python runtime, compiled to WebAssembly, booting on every single Slides tab... to run two files of Python."),
        P("Time for that to go."),
        P("Ported both to JavaScript, line for line. Python's quirks and all: `round()` ties to even, `float()` parsing, the exact same errors on a `10px` width or a zero-size viewBox, even CPython 3.12's `math.hypot`."),
        CODE(code_label("extension/svg-convert.js", "779550d"), S_PYROUND),
        P("Then checked it against the old Pyodide build in headless Chrome. All 138 SVGs in the repo: byte-identical."),
        P("3,000 random SVGs: 3 differ. All three are perfect half-ellipse arcs where the last bit of `pow()` picks a different number of curve pieces. I'll take it."),
        size_bars(),
        P("The server fallback and its host permission went too. Your SVGs never leave the browser."),
        P("One build refused to load. Chrome said the file &ldquo;isn't UTF-8 encoded.&rdquo; It was."),
        P("The culprit? A regex with a literal U+FFFF in it. Chrome won't load content scripts with Unicode noncharacters. Who knew."),
        P("22:40. Small drops keep their detail now."),
        P("Slides stores pasted points exactly as given, and resizes by changing the transform. Which meant points baked at drop size were all the detail a shape would ever get. Now the points go in a frame of about 100,000 units and the transform scales them down."),
        P("One catch: Slides keeps 4 decimals of scale (0.047625 came back 0.0476). So the scale gets rounded first."),
        COMMITS_("779550d"),
    ]),
    dict(id="2026-11-19-2033", date="2026-11-19", time="20:33", title="Same id, twice", blocks=[
        P("Layers needs to find each object's drawing on the canvas."),
        P("Easy enough. Slides draws the current page as `g#editor-<pageId>`, with every object as a `g#editor-<objectId>` inside it. Pages you visited earlier stick around in the DOM at zero size."),
        P("But the ids aren't unique."),
        P("A theme object gets drawn on every page that uses it, under the same id every time. With the theme builder open, one object showed up twice: once in a hidden slide page, once on the layout, 54 px wide."),
        P("`getElementById` grabbed the hidden one. Naturally."),
        DT_DUP_IDS,
        P("New rule: look inside the current page. Never the whole document."),
        P("Also at 20:33: &ldquo;Couldn't find Theme builder in the View menu.&rdquo;"),
        P("The menu opened from a `pointerup` handler. Then the rest of that same click showed up and closed it."),
        P("Fix: wait about 150 ms. Try again."),
        COMMITS_("779550d"),
    ]),
    dict(id="2026-11-16", date="2026-11-16", time="06:51", title="MIT, out. PolyForm Strict, in.", blocks=[
        P("Relicensed the repo from MIT to [PolyForm Strict 1.0.0](https://polyformproject.org/licenses/strict/1.0.0/)."),
        P("The code stays public. Anyone can read it. Use is noncommercial only."),
        P("And the extension? Still free."),
        COMMITS_("2fa04ae"),
    ]),
    dict(id="2026-11-14", date="2026-11-14", time="13:42", title="Edit points can't do curves", tag="1.2.0", blocks=[
        P("Here's a fun one."),
        P("The third slot of a shape entry is its type. Everything I'd pasted so far was `1`, a plain custom shape. `138` is Slides' polyline tool."),
        P("Paste as 138, and Slides' own Edit points lights up. Amazing."),
        P("Then you drag a point."),
        P("Turns out Slides' point editor has no idea what a Bézier curve is:"),
        UL("Curves: the first drag rewrites the whole path as one long Line run. `[0,2,1,222,5,0]` for an S. Every control point becomes a corner.",
           "Holes: the subpaths merge into one, stitched together with stray diagonals.",
           "Type `154`, the curve tool, ignores Cubic opcodes and draws its own spline through every coordinate. A circle made of four cubics comes out a lumpy squircle."),
        P("So 138 only goes to straight-line, single-outline shapes under 150 points."),
        CODE(code_label("cloud/slides_clip.py", "224d953"), S_SHAPETYPE),
        P("Everything else? I built my own editor."),
        P("Double-click any shape and an overlay opens right on the slide. Anchors, handles, pen, undo, zoom. Hit Done and the shape swaps in place."),
        P("The button said Edit as SVG at 13:32. By 13:59 it said Edit Shape. Much better."),
        VIDEO("/static/whats-new/edit-points.mp4", "/static/whats-new/edit-points.jpg",
              "Double-clicking the Vacay palm tree in Google Slides and dragging its points and curve handles",
              "The Vacay palm tree in Edit Shape at 225%, recorded for the 1.2 release."),
        P("13:42. Zoom past Fit and the editor vanished."),
        P("At higher zoom, `#workspace` is the whole zoomed page and runs way off-screen. The editor measured that, clipped itself down to a sliver, and took the shape with it. Now it measures `#workspace-container`, clamped to the window."),
        P("Oh, and 1.2.0 drops the ⌘V step. Dropped SVGs land on click."),
        COMMITS_("224d953", "b4e9e97", "5a383cc", "07af23d"),
    ]),
    dict(id="2026-11-07", date="2026-11-07", time="08:23", title="Light mode only. Three instances, max.", blocks=[
        P("Ads are coming. So Cloud Run is capped at three instances. A traffic spike shouldn't turn into a surprise bill."),
        P("This whole thing runs on about $10 a month. I'd like to keep it that way."),
        P("Also: Reddit's in-app browser forced dark mode on the site and broke it. So now it's light only. `color-scheme: light only`. Done."),
        COMMITS_("3670c66", "7063cab", "6460522"),
    ]),
    dict(id="2026-10-25", date="2026-10-25", time="18:07", title="Roll the film", blocks=[
        P("Final render of the launch film: 18:07. 1080p60 and 2160p60."),
        P("The full cut made it all the way to v9 this afternoon."),
        P("Six minutes earlier, the extension's splash page became the homepage. Six Lottie loops from the film's scenes: install, drop, recolor, scale, reuse, sign-off."),
        P("The old converter moved to [/convert](/convert)."),
        COMMITS_("0317b59"),
    ]),
    dict(id="2026-10-20", date="2026-10-20", time="23:04", title="Seven animatics, one night", blocks=[
        P("Voiceover mix locked at 23:04."),
        P("Animatic v1 at 23:26. v7 at 01:44."),
        P("Somewhere in between, at 23:41: `svgslides_mark_final.svg`. The amber SVG + square."),
        P("That's the mark."),
    ]),
    dict(id="2026-08-02", date="2026-08-02", time="18:10", title="Not everything starts as an SVG", blocks=[
        P("Sometimes all you've got is a PNG."),
        P("Back in May I wrote `png_to_svg.sh` to trace them with ImageMagick and potrace. Today it got an AppleScript droplet. Drag PNGs (or a whole folder of them) onto the icon. Get SVGs back."),
        CODE("png_to_svg_droplet.applescript", S_DROPLET),
    ]),
    dict(id="2026-07-29", date="2026-07-29", time="05:35", title="Live.", blocks=[
        P("SVG ➔ Slides is live on the Google Workspace Marketplace."),
        P("The extension's Chrome Web Store listing is up too. [svgslid.es/chrome](/chrome) points right at it."),
        P("Swapped the site type at 05:35. Overpass for headlines, Verdana for body. Early web 2.0 vibes. The Basecamp lineage."),
        P("Barlow Semi Condensed and Inter had a good week."),
        COMMITS_("04a49a1", "7a5e069"),
    ]),
    dict(id="2026-07-28", date="2026-07-28", time="22:12", title="Notes from review", blocks=[
        P("Marketplace review came back with two asks. A support page. And the backend listed in `urlFetchWhitelist`."),
        P("Easy."),
        P("Also set up `svgslid.es/chrome` to redirect to the Web Store listing. Problem: a bare redirect previews as nothing in chat apps. So it's a real page now, with OpenGraph tags and a JavaScript redirect."),
        P("The meta refresh lasted seven minutes."),
        COMMITS_("c7326db", "2879af7", "c8fa21f", "80e93c4"),
    ]),
    dict(id="2026-07-26", date="2026-07-26", time="10:24", title="Shot list", blocks=[
        P("Planning the launch animations. Three of them: Import. Edit. Reuse."),
        P("30 fps. 16:9. One simplified Slides set shared across all three. The demo is the Vacay.com pitch deck, and the file chip reads `vacay_com.svg`."),
        P("Every interaction state gets its own layer: cursor, copy cursor, copy badge, selection, drop plus, fill popup, active swatch, snap guide."),
    ]),
    dict(id="2026-07-24", date="2026-07-24", time="22:53", title="Rejected for... activeTab?", tag="1.0.1", blocks=[
        P("The Chrome Web Store rejected 1.0.0."),
        P("The reason? Requesting `activeTab` without using it."),
        P("Fair. It was left over from the popup I cut two days earlier. The extension doesn't call a single `chrome.*` API."),
        CODE(code_label("extension/manifest.json", "2be6a46"), S_MANIFEST, diff=True),
        P("1.0.1. Back in the queue."),
        COMMITS_("2be6a46"),
    ]),
    dict(id="2026-07-22", date="2026-07-22", time="22:35", title="Do one thing.", tag="1.0.0", blocks=[
        P("Cut the popup. Cut the bulk uploader."),
        P("The extension does one thing now: take an SVG you drop on a Slides tab. No toolbar icon. Nothing else."),
        P("One purpose is easier for reviewers to approve. And it needs fewer permissions."),
        P("Pyodide is bundled right into the extension (about 13 MB), so conversion happens in the page. The server's just the backup."),
        P("New icon set for the extension. A yellow SVG mark for the site. Site type in Barlow Semi Condensed and Inter."),
        COMMITS_("dd7fcce", "fd77279"),
    ]),
    dict(id="2026-07-18", date="2026-07-18", time="10:22", title="It's the tooltip!", blocks=[
        P("Started a Chrome extension at 09:52."),
        P("By 10:22 I'd ditched the plan to find Slides' canvas in the DOM. Placement gets estimated from the window size and Slides' default layout, fitted to 20% of the slide."),
        P("True native size was a terrible default anyway. A 16 px icon pastes as a speck. A 2,000 px logo runs right off the slide."),
        P("Drag and drop is the whole UI. A capture-phase `drop` listener on `document` grabs .svg files before Slides ever sees them. Every other drop sails through untouched."),
        P("A ghost follows your cursor. Click to place. Click again to copy. ⌘V."),
        P("Then paste stopped working. For most of the day."),
        P("Slides' real paste target is a hidden iframe, `docs-texteventtarget-iframe`. Inside it sits a contenteditable div labeled &ldquo;Document content.&rdquo; Focus the iframe from the parent page, and the inner document just sits there on `body`."),
        P("You have to reach in and focus the div yourself."),
        DT_PASTE_TARGET,
        CODE(code_label("extension/content.js", "dd7fcce"), S_FOCUS),
        P("And then the other shoe dropped. Any visible element the extension added that could take focus broke paste. Including the hint tooltip."),
        P("It's the tooltip!"),
        P("So the UI is cursor states and a tiny HUD now. No buttons."),
        P("Two more rules, learned the hard way."),
        P("One: the async Clipboard API sticks `web ` in front of custom types. I read one back to make sure. So it can't write the type Slides is listening for."),
        P("Two: `execCommand('copy')` only works inside a synchronous user gesture. So the file converts in the page the moment it's dropped. A round trip to the server at click time would close the window."),
        flows("Why conversion runs in the page.",
              ("In the page", flow(("Drop", "conversion starts"), ("Click 1", "place"), ("Click 2", "copy, same gesture", "ok"), ("⌘V", "", "ok"))),
              ("Via server", flow(("Drop", ""), ("Click 2", "request sent"), ("Response", "gesture is over", "bad"), ("copy fails", "", "bad")))),
        COMMITS_("753ac3c", "e5f2c0b", "dd7fcce"),
    ]),
    dict(id="2026-07-16-0714", date="2026-07-16", time="07:14", title="⌘V is the feature", blocks=[
        P("05:09. Drafted the reply to Google's reviewer."),
        P("`presentations` is gone from the project entirely. Three scopes left: `presentations.currentonly`, `script.external_request`, `script.container.ui`."),
        P("Here's the thing about the add-on: it can't paste for you. Browsers block programmatic paste."),
        P("So the dialog has exactly one job. Get you to press ⌘V."),
        P("It converts on drop. Focuses Copy. Then shows a green Paste to slide card that stays put until your next keypress."),
        P("A card on a timer could vanish before anyone reads it. And that's the one step you can't miss."),
        COMMITS_("a9da6a0", "639357d", "9444d88"),
    ]),
    dict(id="2026-07-16-0042", date="2026-07-16", time="00:42", title="Copies fine, pastes nothing", blocks=[
        P("The payload goes on the clipboard. Slides takes the paste."),
        P("And... nothing."),
        P("No shape. No error. Not a peep in the console."),
        P("Here's how midnight went, by commit:"),
        UL(f'23:58 &middot; matched a native copy harder: dct, ds, cses, sm, autotext_content. <a href="{GH("a0ad56a")}">a0ad56a</a>',
           f'00:05 &middot; 4-decimal scale, integer positions. <a href="{GH("eeeb3b0")}">eeeb3b0</a>',
           f'00:20 &middot; threw all that out for the minimal structure SketchyShapes uses. <a href="{GH("1ca72c9")}">1ca72c9</a>',
           f'00:27 &middot; dropped text/plain, text/html and the clip id. <a href="{GH("e4c31d6")}">e4c31d6</a>',
           f'00:42 &middot; flat pathMetadata, plus a missing <code>[1, 1]</code> prefix. <a href="{GH("17a0c25")}">17a0c25</a>'),
        P("Copying a native capture more faithfully? Wrong direction entirely."),
        P("What got me out was [Tikolu/SketchyShapes](https://github.com/Tikolu/SketchyShapes), an open-source converter with a much smaller payload that pastes just fine. Compared the two byte for byte. Path metadata has to be one flat array. And the path record starts with `[1, 1, …]`."),
        P("That's it. That was the whole bug."),
        CODE(code_label("cloud/slides_clip.py", "17a0c25"), S_PATHMETA, diff=True),
        INSPECTOR,
        P("Pasted. A real shape on the slide. Editable."),
        P("Huzzah!"),
        P("Kept going anyway. Thumbnails in the dialog to match Slides' own import picker, one group per SVG, a toolbar icon. Last commit 01:30."),
        COMMITS_("1ca72c9", "e4c31d6", "17a0c25", "cf59cce", "eb68113"),
    ]),
    dict(id="2026-07-15", date="2026-07-15", time="22:25", title="Scope denied.", blocks=[
        P("Google refused the full `presentations` scope: &ldquo;not a supported use case for Full Slides Access APIs.&rdquo;"),
        P("The add-on opens a second file, so it needs that scope. Appeal, or find another way in."),
        P("There's always another way in."),
        P("Copy a shape in Slides and it lands on your clipboard under Slides' own MIME type. As JSON. Paste it back, and Slides rebuilds the shape."),
        P("So if the add-on writes that JSON and you paste it, the insert never touches the Slides API at all."),
        CODE("what a native copy carries, as the first encoder mirrored it", S_NATIVE_TYPES),
        P("Built `clipboard-inspector.html` to see what's actually in there. A box you paste into, and it dumps every type."),
        P("Then calibrated against a native rectangle, 75 × 75 px at the slide's top-left:"),
        CODE(code_label("cloud/slides_clip.py", "5d15ee8"), S_CALIB),
        flows("Same file, two routes into the open slide.",
              ("June", flow(("SVG", ""), ("Cloud Run", ".pptx"), ("Drive", "upload"), ("SlidesApp.openById()", "clone into slide"), ("scope: `presentations`", "refused", "badb"))),
              ("July", flow(("SVG", ""), ("Cloud Run", "clipboard JSON"), ("copy event", "setData"), ("⌘V", "native shapes", "ok"), ("scope: `presentations.currentonly`", "reads slide size only", "okb")))),
        P("23:42. Container crashed on boot. The Dockerfile never copied `slides_clip.py`. Classic."),
        COMMITS_("5d15ee8", "242d6b6"),
    ]),
    dict(id="2026-07-06", date="2026-07-06", title="Seven days", blocks=[
        P("Converted files now expire after seven days. A daily job cleans them up."),
        P("Files in a Shared Drive can't change owner. So the share message tells people to make a copy."),
        P("Per-user OAuth would fix ownership. It would also reopen the whole scope fight."),
        P("Not now."),
    ]),
    dict(id="2026-07-01", date="2026-07-01", title="Shelved.", blocks=[
        P("Wrote up `LIBRARY_SPEC.md`. Brand kits in a Slides sidebar. Free, Team and Org tiers. Postgres and GCS behind it."),
        P("Shelved it the same day."),
        P("None of it matters until the basic insert clears review."),
    ]),
    dict(id="2026-06-29", date="2026-06-29", title="Skip the line", blocks=[
        P("Restricted-scope review takes four to six weeks."),
        P("Nope. Withdrew the request and shared test deployments with friends instead."),
        P("They can use it now. The review can wait."),
    ]),
    dict(id="2026-06-28", date="2026-06-28", title="The whole idea is vectors in Slides", blocks=[
        P("The web version still ends with a file you have to import. Meh."),
        P("Next up: a Slides add-on that drops shapes straight into whatever deck you have open."),
        P("There was a simpler option on the table. An image."),
        P("Definitely not. The whole idea is vectors in Slides."),
        P("For now it goes like this: the add-on sends SVGs to Cloud Run, gets a .pptx back, uploads it to Drive, opens it with `SlidesApp.openById()`, clones the shapes into the current slide, groups them, and sizes them to 25% of the slide height."),
        P("It works. But opening a second file means asking for the full `presentations` scope."),
        flows("The June route.", ("Add-on", flow(("SVG", ""), ("Cloud Run", ".pptx"), ("Drive", "upload"), ("SlidesApp.openById()", "second file"), ("clone, group, size", "25% of slide height")))),
        P("(None of this gets committed until July 15.)"),
    ]),
    dict(id="2026-06-04", date="2026-06-04", time="14:10", title="currentColor, and the letter t", blocks=[
        P("Three bugs and a cleanup."),
        P("`fill=\"currentColor\"` went to the color parser and came back `None`. Shape gone. Now it resolves to the inherited fill."),
        P("Material Symbols draws its circles with `t`, the smooth quadratic. There was no handler for it, so the pen never moved. Every segment after that landed in the wrong spot."),
        P("And the bounding box was counting Bézier control points, which sit outside the curve. The cancel icon's aspect ratio went from 0.78 to a clean 1.0."),
        P("Inkscape only runs now when a file has text or a real stroke. On clean fill-only icons it was rearranging stuff that was fine to begin with."),
        FIG("/static/devlog/may17-converter.png", "Six sample SVGs above, and below them what the May 17 converter produced: a star and a square with a hole come through; a stroked house and a checkmark fill solid black; two arcs flatten to a hairline; a gradient disappears.",
            "Six of the [/specs](/specs) samples rerun through the May 17 converter (<a href=\"" + GH("db87da0") + "\">db87da0</a>), rendered from its .pptx. Top: the source. Bottom: May 17. Strokes fill solid black, arcs flatten to a hairline, the gradient disappears.",
            1524, 396, "/static/devlog/may17-converter.webp"),
        P("Also wrote down why I'm doing any of this, for the site: where there should be crisp icons and logos, there are crunchy PNGs."),
        COMMITS_("913041a", "73b2df5"),
    ]),
    dict(id="2026-06-03", date="2026-06-03", time="22:04", title="Real SVGs are messy", blocks=[
        P("The first real-world SVGs broke it. Of course they did."),
        P("Sixteen commits today. Three of them just say &ldquo;trigger build.&rdquo;"),
        P("Strokes become filled outlines now, so they recolor like everything else. `stroke_to_outline()` samples each segment 20 times, offsets left and right with miter joins (bevel past 4×), and closes the ring. A closed path becomes two rings, and nonzero fill turns that into a donut."),
        P("Arcs get converted to cubics first. One per 90° slice."),
        CODE("from the commit messages, 22308eb and 7697851", S_GEOM),
        P("`defs`, `clipPath` and `mask` don't render anymore. Canvas-sized background rectangles get skipped. Gradients make it into the .pptx."),
        P("Text and strokes with width go through Inkscape on the server. Nobody has to install a thing."),
        COMMITS_("22308eb", "7697851", "09c580f", "7b633c9", "2dbc561"),
    ]),
    dict(id="2026-06-02", date="2026-06-02", time="23:47", title="Three walls in 80 minutes", blocks=[
        P("Not everyone wants to set up launchd. Fair enough."),
        P("So: a web version. FastAPI on Cloud Run. Upload your SVGs, get a Drive link to the .pptx."),
        P("First commit at 22:27. Then three walls, one after another:"),
        UL(f'The org policy forbids service-account keys. Workload Identity instead. No key file anywhere. <a href="{GH("858f0a4")}">858f0a4</a>',
           f'gcr.io had no repository. The image moved to Artifact Registry. <a href="{GH("934fc15")}">934fc15</a>',
           f'Uploads failed on quota. Service accounts get no Drive storage, so files go to a Shared Drive. <a href="{GH("3baeaad")}">3baeaad</a>'),
        CODE(code_label("cloud/drive.py", "3baeaad"), S_DRIVE, diff=True),
        P("Working by 23:47."),
        COMMITS_("5097372", "858f0a4", "934fc15", "3baeaad"),
    ]),
    dict(id="2026-05-31", date="2026-05-31", title="Mac OS 9, briefly", blocks=[
        P("Gave the converter page a Mac OS 9 makeover. ChicagoFLF and all."),
        P("Reverted it the next day. Plain CSS. Browser defaults. No logo."),
        P("`ChicagoFLF.ttf` is still sitting in `/static`, though. Nothing loads it."),
    ]),
    dict(id="2026-05-30", date="2026-05-30", title="svgslid.es", blocks=[
        P("svgsuite? Taken. svgenie? Taken."),
        P("svgslid.es says exactly what it does. And it was available."),
        P("Bought it the same day."),
    ]),
    dict(id="2026-05-17", date="2026-05-17", time="12:34", title="A folder that makes slides", blocks=[
        P("Google Slides can't import an SVG."),
        P("Paste one in and it lands as a flat picture. Every way around that is a detour: EMF, Google Drawings, Keynote's break-apart. Every. Single. File."),
        P("But here's what Slides does keep: custom geometry. Write a .pptx shape as DrawingML `<a:custGeom>`, and it survives the import as a real, editable shape."),
        P("So that's the plan. One `<p:sp>` per SVG path. Let Slides' own importer do the rest."),
        CODE(code_label("svg_to_slides.py", "db87da0"), S_CUSTGEOM),
        P("OAuth to the Drive API? No thanks. Wrangling cloud and OAuth is a royal pain."),
        P("So the trigger is a folder. Drop SVGs in, a launchd job converts them, and the .pptx moves into Drive Desktop's sync folder."),
        flows("Version one, end to end.",
              ("Mac", flow(("SVG", "drop folder"), ("launchd", "every 5 s"), ("svg_to_slides.py", "custGeom .pptx"), ("Drive Desktop", "syncs"), ("Slides", "opens the .pptx", "ok")))),
        P("Small snag: macOS Sequoia ignored both Folder Actions and launchd's `WatchPaths`. No error. Nothing in the log."),
        P("TCC also keeps launchd out of Documents, Desktop and CloudStorage. So the drop folder lives in `~/Library/Application Support`, and the job just checks every five seconds."),
        CODE("watch/com.user.svg-to-slides.plist &middot; <a href=\"" + GH("db87da0") + "\">db87da0</a>", S_PLIST),
        P("First session with Claude Code."),
        P("The README is a man page. And seven of today's twelve commits are about the README's icon. Priorities."),
        COMMITS_("db87da0", "1906099", "340f3a5"),
    ]),
]


# ------------------------------------------------------------- cadence
def cadence():
    start = dt.date(2026, 5, 17)
    end = max([dt.date.fromisoformat(d) for d in DAYS] + [dt.date.fromisoformat(e["date"]) for e in ENTRIES])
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
    y, m = start.year, start.month
    while dt.date(y, m, 1) <= end:
        first = max(start, dt.date(y, m, 1))
        pct = (first - start).days / n * 100
        months.append(f'<span style="left:{pct:.2f}%">{first.strftime("%b")}</span>')
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    total = sum(DAYS.values())
    return (f'<figure class="dl-cad"><svg viewBox="0 0 {n * W} 72" preserveAspectRatio="none" role="img" '
            f'aria-label="Commits per day from {start.strftime("%B")} {start.day} to {end.strftime("%B")} {end.day}, {end.year}; {total} in total">'
            f'<line x1="0" y1="60.5" x2="{n * W}" y2="60.5"/>{"".join(bars)}{"".join(dots)}</svg>'
            f'<div class="months">{"".join(months)}</div>'
            f'<figcaption>{total} commits across every branch, {start.strftime("%b")} {start.day} to {end.strftime("%b")} {end.day}. Dots mark days with an entry.</figcaption></figure>')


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
    <p class="lede">Notes from building SVG to Slides, as it happened. Newest first. Every commit links to the source on GitHub.</p>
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
    md = ["# SVG to Slides dev log", "", "Notes from building SVG to Slides, as it happened. Newest first.", ""]
    for e in ENTRIES:
        d = dt.date.fromisoformat(e["date"])
        stamp = d.strftime("%a, %b ") + str(d.day) + ", " + str(d.year) + (f" {e['time']}" if e.get("time") else "")
        md += [f"## {plain(e['title'])}" + (f" ({e['tag']})" if e.get("tag") else ""), "", stamp, ""]
        for b in e["blocks"]:
            t = block_md(b)
            if t:
                md += [t, ""]
    return doc, "\n".join(md)
