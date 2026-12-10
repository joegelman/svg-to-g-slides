"""Icon library: search API, SVG downloads, hub/set/icon pages and sitemaps.

The database (data/icons.db) is built during the Docker build by tools/icons/build_db.py from the
Iconify set packages pinned in tools/icons/sets.lock.json. Pages are rendered into
static/_icons/shell.html (site head, nav and footer; made by tools/icons/build_shell.py).
"""
import html
import json
import re
import sqlite3
import threading
import zlib
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response

router = APIRouter()
DB_PATH = Path(__file__).parent / "data" / "icons.db"
SHELL = Path(__file__).parent / "static" / "_icons" / "shell.html"
SITE = "https://svgslid.es"
PAGE = 96
SET_PAGE = 240
SITEMAP_CHUNK = 40000

_local = threading.local()


def db():
    con = getattr(_local, "con", None)
    if con is None:
        if not DB_PATH.exists():
            raise HTTPException(503, "Icon library is not built on this server.")
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro&immutable=1", uri=True, check_same_thread=False)
        con.row_factory = sqlite3.Row
        _local.con = con
    return con


# ---------------------------------------------------------------- search

SYN = {}
for group in [
    "trash delete bin remove garbage", "home house", "user person account profile avatar people",
    "settings gear cog preferences config", "search magnifier find zoom", "mail email envelope inbox",
    "close x cancel cross dismiss", "add plus new create", "edit pencil pen write compose",
    "chart graph analytics stats", "calendar date event schedule", "cart basket shop shopping bag",
    "money dollar currency cash payment", "heart like love favorite", "star rating favorite",
    "warning alert caution danger", "info information help question", "phone call telephone",
    "lock security secure padlock", "image photo picture gallery", "video film movie camera",
    "chat message comment bubble speech conversation", "bell notification alarm",
    "link chain url", "share network", "globe world earth internet web", "map location pin marker place",
    "clock time watch history", "file document page paper", "folder directory", "check tick done success ok",
    "menu hamburger bars", "download save", "upload send", "refresh reload sync", "eye view visible show",
    "team group users", "rocket launch startup", "bulb idea light lightbulb", "target goal aim",
    "shield protect security", "key password", "cloud storage", "code developer programming",
]:
    ws = group.split()
    for w in ws:
        SYN.setdefault(w, set()).update(x for x in ws if x != w)

STYLES = ("outline", "solid", "duotone", "color")
KINDS = ("icon", "brand", "emoji", "flag")


def fts_query(q):
    toks = re.findall(r"[a-z0-9]+", (q or "").lower())[:6]
    parts = []
    for t in toks:
        alts = [t] + sorted(SYN.get(t, ()))[:6]
        parts.append("(" + " OR ".join(f'"{a}"' + ("*" if len(a) > 1 else "") for a in alts) + ")")
    return " AND ".join(parts)


def _filters(set_=None, style=None, kind=None, license=None, collection=None):
    where, args = [], []
    if set_:
        sets = [s for s in set_.split(",") if s][:20]
        where.append("i.prefix IN (%s)" % ",".join("?" * len(sets))); args += sets
    if style:
        ss = [s for s in style.split(",") if s in STYLES]
        if ss: where.append("i.style IN (%s)" % ",".join("?" * len(ss))); args += ss
    if kind:
        ks = [k for k in kind.split(",") if k in KINDS]
        if ks: where.append("i.kind IN (%s)" % ",".join("?" * len(ks))); args += ks
    if license == "no-credit":
        where.append("s.attribution = 0")
    elif license == "credit":
        where.append("s.attribution = 1")
    if collection:
        where.append("s.category = ?"); args.append(collection)
    return where, args


@lru_cache(maxsize=2048)
def _search(q, set_, style, kind, license, collection, sort, page, limit, facets):
    con = db()
    fq = fts_query(q)
    where, args = _filters(set_, style, kind, license, collection)
    if fq:
        base = "FROM icons_fts f JOIN icons i ON i.id = f.rowid JOIN sets s ON s.prefix = i.prefix WHERE icons_fts MATCH ?"
        bargs = [fq]
        exact = (q or "").strip().lower().replace(" ", "-")
        order = {"name": "i.name, s.rank", "set": "s.rank, i.name"}.get(
            # Lower is better: text relevance, then popular sets first, with a bonus for an exact name.
            # The typed words outrank their synonyms.
            # Tiers: exact name in a popular set, name containing the typed word, exact name elsewhere,
            # then synonym matches. Within a tier, text relevance plus set popularity.
            sort, "CASE WHEN i.name = ? THEN (CASE WHEN s.featured THEN 0 ELSE 2 END) "
                  "WHEN instr(i.name, ?) > 0 THEN 1 ELSE 3 END, "
                  "CASE WHEN i.name = ? THEN s.rank ELSE 0 END, "
                  "bm25(icons_fts, 10.0, 2.0) + s.rank * 0.4, length(i.name)")
        lead = (re.findall(r"[a-z0-9]+", (q or "").lower()) or [""])[0]
        oargs = [] if sort in ("name", "set") else [exact, lead, exact]
    else:
        base = "FROM icons i JOIN sets s ON s.prefix = i.prefix WHERE 1"
        bargs, oargs = [], []
        order = {"name": "i.name, s.rank", "set": "s.rank, i.name"}.get(sort, "i.ord")
    w = "".join(" AND " + c for c in where)
    rows = con.execute(
        f"SELECT i.prefix, i.name, i.w, i.h, i.l, i.t, i.body, i.style, i.kind, s.attribution {base}{w} ORDER BY {order} LIMIT ? OFFSET ?",
        bargs + args + oargs + [limit, page * limit]).fetchall()
    total = con.execute(f"SELECT count(*) {base}{w}", bargs + args).fetchone()[0]
    out = {"total": total, "page": page, "items": [_item(r) for r in rows]}
    if facets:
        fc = {}
        for col, name in (("i.style", "style"), ("i.kind", "kind"), ("s.attribution", "credit"), ("s.category", "collection")):
            # Each facet counts with every other filter applied, but not its own.
            fw, fa = _filters(set_, None if name == "style" else style, None if name == "kind" else kind,
                              None if name == "credit" else license, None if name == "collection" else collection)
            fws = "".join(" AND " + c for c in fw)
            fc[name] = {str(k): n for k, n in con.execute(
                f"SELECT {col}, count(*) {base}{fws} GROUP BY 1 ORDER BY 2 DESC LIMIT 30", bargs + fa)}
        fw, fa = _filters(None, style, kind, license, collection)
        fws = "".join(" AND " + c for c in fw)
        fc["set"] = {k: n for k, n in con.execute(
            f"SELECT i.prefix, count(*) {base}{fws} GROUP BY 1 ORDER BY 2 DESC LIMIT 60", bargs + fa)}
        out["facets"] = fc
    return out


def _item(r):
    return {"set": r["prefix"], "name": r["name"], "vb": [r["l"], r["t"], r["w"], r["h"]],
            "body": zlib.decompress(r["body"]).decode(), "style": r["style"], "kind": r["kind"],
            "credit": bool(r["attribution"])}


@router.get("/api/icons/search")
def api_search(q: str = "", set: str = "", style: str = "", kind: str = "", license: str = "",
               collection: str = "", sort: str = "", page: int = Query(0, ge=0, le=400),
               limit: int = Query(PAGE, ge=1, le=200), facets: int = 1, licence: str = ""):
    # `licence` is the parameter's pre-Dec 2026 spelling; old links and agents still send it.
    res = _search(q.strip()[:80], set, style, kind, license or licence, collection[:60], sort, page, limit, bool(facets))
    return JSONResponse(res, headers={"Cache-Control": "public, max-age=3600"})


@lru_cache(maxsize=1)
def _sets():
    return [dict(r) for r in db().execute("SELECT * FROM sets ORDER BY rank, total DESC")]


def _set(prefix):
    for s in _sets():
        if s["prefix"] == prefix:
            return s
    return None


@router.get("/api/icons/sets")
def api_sets():
    return JSONResponse([{k: s[k] for k in ("prefix", "name", "total", "license", "license_title", "license_url", "attribution",
                                            "author", "category", "palette", "brand", "featured")} for s in _sets()],
                        headers={"Cache-Control": "public, max-age=86400"})


NOT_FOUND = Path(__file__).parent / "static" / "404.html"


def not_found():
    return FileResponse(NOT_FOUND, status_code=404)


def _icon(prefix, name):
    r = db().execute("SELECT i.*, s.attribution FROM icons i JOIN sets s ON s.prefix = i.prefix WHERE i.prefix = ? AND i.name = ?",
                     (prefix, name)).fetchone()
    if not r:
        raise HTTPException(404)
    return r


def credit_line(s, name):
    who = f" by {s['author']}" if s["author"] else ""
    return f"“{name}” icon from {s['name']}{who}, {s['license_title']} ({s['license_url'] or s['license']})"


def svg_text(r, color="#000000", size=None):
    body = zlib.decompress(r["body"]).decode()
    if color:
        body = body.replace("currentColor", color)
    w, h = r["w"], r["h"]
    sz = f' width="{size:g}" height="{size * h / w:g}"' if size else f' width="{w:g}" height="{h:g}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"{sz} '
            f'viewBox="{r["l"]:g} {r["t"]:g} {w:g} {h:g}">{body}</svg>')


@router.get("/api/icons/icon/{prefix}/{name}")
def api_icon(prefix: str, name: str):
    r = _icon(prefix, name); s = _set(prefix)
    return JSONResponse({**_item(r), "set_name": s["name"], "author": s["author"], "author_url": s["author_url"],
                         "license": s["license"], "license_title": s["license_title"], "license_url": s["license_url"],
                         "credit_line": credit_line(s, name), "palette": bool(s["palette"]),
                         "url": f"/icons/{prefix}/{name}", "cats": [c for c in r["cats"].split("|") if c]},
                        headers={"Cache-Control": "public, max-age=86400"})


_HEX = re.compile(r"^[0-9a-fA-F]{6}$")


@router.get("/icons/{prefix}/{name}.svg")
def icon_svg(prefix: str, name: str, color: str = "000000", download: int = 0):
    r = _icon(prefix, name); s = _set(prefix)
    c = "#" + color if _HEX.match(color or "") else "#000000"
    note = html.escape(credit_line(s, name)).replace("--", "-‐")
    text = f"<!-- {note}. {SITE}/icons/{prefix}/{name} -->\n" + svg_text(r, c)
    headers = {"Cache-Control": "public, max-age=86400", "X-Robots-Tag": "noindex"}
    if download:
        headers["Content-Disposition"] = f'attachment; filename="{prefix}-{name}.svg"'
    return Response(text, media_type="image/svg+xml", headers=headers)


# ---------------------------------------------------------------- markdown twins (for agents)

def wants_md(request):
    return "text/markdown" in request.headers.get("accept", "")


def md_response(text, canonical):
    return Response(text, media_type="text/markdown; charset=utf-8", headers={
        "Link": f'<{SITE}{canonical}>; rel="canonical"', "X-Robots-Tag": "noindex", "Cache-Control": "public, max-age=3600"})


AGENT_NOTE = (
    "## For agents\n"
    f"- Search (JSON): {SITE}/api/icons/search?q=<words>&style=outline|solid|duotone|color&kind=icon|brand|emoji|flag"
    "&license=no-credit|credit&set=<prefix>&page=0 (96 per page; each item has set, name, viewBox, SVG body, style, kind, credit)\n"
    f"- One icon (JSON: SVG body, license, credit line): {SITE}/api/icons/icon/<set>/<name>\n"
    f"- SVG file: {SITE}/icons/<set>/<name>.svg (optional ?color=RRGGBB replaces currentColor)\n"
    f"- Every icon page and set page also answers as Markdown at the same URL plus .md.\n"
)


def faq_hub(n, ns):
    return [
        ("Where can I get free icons for Google Slides?",
         f"At svgslid.es/icons: {n:,} open-license icons from {ns} sets, including Lucide, Material Symbols, Tabler, Phosphor, "
         "brand logos, emoji and flags. Click an icon, press Copy for Slides, and paste it into your slide."),
        ("Do the icons stay editable in Google Slides?",
         "Yes. They paste as native Slides shapes, not pictures, so you can recolor, resize and reshape them. "
         "Each icon arrives as one group."),
        ("Can I copy several icons at once?",
         "Yes. Select up to 48 icons, press Copy for Slides, and paste: they land in a neat grid on the slide. "
         "You can also download the selection as a ZIP of SVG files with a credits list."),
        ("Do I need to credit the icons?",
         "Most sets (MIT, Apache 2.0, ISC, CC0 and similar) need no credit on the slide. Sets under CC BY do: "
         "their icons are marked Credit required and show the exact credit line to copy."),
        ("Can I use brand logos?",
         "The logo sets are open-license drawings, but the marks belong to their owners. Using a logo can need the owner's permission."),
        ("Do I need the Chrome extension?",
         "No. Copy for Slides works from this page in any desktop browser. The free SVG to Slides extension adds "
         "drag and drop for your own SVG files and tools to edit points, combine shapes and more."),
    ]


def faq_set(s):
    credit = (f"Yes. {s['name']} is licensed {s['license_title']}, which requires credit. Each icon page gives the exact line "
              "to put on the slide or in the deck." if s["attribution"] else
              f"No credit is needed on the slide. {s['name']} is licensed {s['license_title']}; keep the license notice if you "
              "redistribute the SVG files themselves.")
    return [
        (f"Can I use {s['name']} icons in Google Slides?",
         f"Yes. All {s['total']:,} {s['name']} icons on this page can be copied into Google Slides as editable shapes: click one, "
         "press Copy for Slides, then paste. Or download the SVG."),
        (f"Do I need to credit {s['name']}?", credit),
        (f"Can I change the color of {s['name']} icons in Slides?",
         "Yes. They paste as native shapes, so the fill color picker recolors them. You can also pick a color before copying."
         if not s["palette"] else
         "They keep their own colors when pasted, as native shapes you can recolor one part at a time."),
    ]


def faq_html(items):
    return ('<section class="faq"><h2>Questions</h2>' + "".join(
        f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>" for q, a in items) + "</section>")


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


# ---------------------------------------------------------------- pages

def _shell():
    return SHELL.read_text()


def page(title, desc, canonical, main, robots="index,follow", jsonld=None, md=None):
    t = _shell()
    if len(title) > 60 and title.endswith(" | SVG to Slides"):  # keep search titles to what Google shows
        title = title[: -len(" | SVG to Slides")]
    if robots == "index,follow":
        robots = "index,follow,max-snippet:-1,max-image-preview:large"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j)}</script>' for j in (jsonld or []))
    if md:
        ld += f'\n  <link rel="alternate" type="text/markdown" href="{md}">'
    
    for k, v in (("{{TITLE}}", html.escape(title)), ("{{DESC}}", html.escape(desc)),
                 ("{{CANONICAL}}", SITE + canonical), ("{{ROBOTS}}", robots), ("{{JSONLD}}", ld), ("{{MAIN}}", main)):
        t = t.replace(k, v)
    return HTMLResponse(t, headers={"Cache-Control": "public, max-age=3600"})


def tile(it, pick=True):
    vb = " ".join(str(v) for v in it["vb"])
    n = html.escape(it["name"]); p = html.escape(it["set"])
    btn = f'<button type="button" class="pick" aria-pressed="false" aria-label="Select {n} ({p})"></button>' if pick else ""
    return (f'<div class="ic" data-k="{p}:{n}"><a href="/icons/{p}/{n}" title="{n} ({p})">'
            f'<svg viewBox="{vb}" aria-hidden="true">{it["body"]}</svg><span>{n}</span></a>{btn}</div>')


def crumbs(*parts):
    items = [("SVG to Slides", "/")] + ([("Icons", "/icons")] if parts and parts[0][0] != "Icons" else []) + list(parts)
    vis = " &rsaquo; ".join(f'<a href="{u}">{html.escape(n)}</a>' if u else html.escape(n) for n, u in items)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": SITE + u} if u else {})} for i, (n, u) in enumerate(items)]}
    return f'<p class="crumb">{vis}</p>', ld


def browser(state):
    """The search and filter bar plus an empty results grid; icons.js fills and drives it."""
    return (f'<div id="ib" class="ib" data-state="{html.escape(json.dumps(state))}">'
            '<form class="ib-bar" role="search" onsubmit="return false">'
            '<input id="ib-q" type="search" placeholder="Search 550,000 icons" aria-label="Search icons" autocomplete="off">'
            '</form><div id="ib-filters" class="ib-filters"></div>'
            '<p id="ib-count" class="ib-count" aria-live="polite"></p>'
            '<div id="ib-grid" class="ib-grid">{GRID}</div><div id="ib-more" class="ib-more"></div></div>'
            '<aside id="tray" class="tray" hidden aria-label="Icon details"></aside>')


@lru_cache(maxsize=1)
def _totals():
    con = db()
    n = con.execute("SELECT count(*) FROM icons").fetchone()[0]
    return n, len(_sets())


@router.get("/icons")
def icons_hub(request: Request):
    n, ns = _totals()
    first = _search("", "", "", "", "", "", "", 0, PAGE, False)
    sets = _sets()
    feat = [s for s in sets if s["featured"]]
    cr, crld = crumbs(("Icons", None))
    chips = "".join(f'<a href="/icons/{s["prefix"]}" title="{s["total"]:,} icons, {html.escape(s["license_title"])}">'
                    f'{html.escape(s["name"])}</a>' for s in feat)
    main = (f'<div class="wrap">{cr}<h1>Free icons for Google Slides</h1>'
            f'<p class="lede">{n:,} open-license icons from {ns} sets. Click one, press Copy for Slides, then paste into your deck '
            'with Cmd+V (Ctrl+V on Windows). It lands as shapes you can recolor and resize, with no extension and no account.</p>'
            + f'<nav class="setstrip" aria-label="Popular sets">{chips}<a href="/icons/sets">All {ns} sets &rarr;</a></nav>'
            + browser({}).replace("{GRID}", "".join(tile(i) for i in first["items"])) + '</div>')
    faq = faq_hub(n, ns)
    main = main[:-len('</div>')] + faq_html(faq) + '</div>'
    robots = "noindex,follow" if request.url.query else "index,follow"
    ld = [crld, faq_ld(faq), {
        "@context": "https://schema.org", "@type": "CollectionPage", "name": "Free icons for Google Slides", "url": SITE + "/icons",
        "description": f"{n:,} open-license icons from {ns} sets that paste into Google Slides as editable shapes.",
        "isPartOf": {"@type": "WebSite", "name": "SVG to Slides", "url": SITE},
        "hasPart": [{"@type": "Collection", "name": s["name"], "url": f"{SITE}/icons/{s['prefix']}"} for s in feat]}]
    return page("Free Icons for Google Slides (550,000+, Editable) | SVG to Slides",
                f"Search {n:,} free icons and logos and paste them into Google Slides as editable shapes. "
                "Lucide, Material, Tabler, Phosphor, brand logos, emoji and more.", "/icons", main, robots, ld, md="/icons.md")


@router.get("/icons.md", include_in_schema=False)
def icons_hub_md():
    n, ns = _totals()
    sets = _sets()
    out = [f"# Free icons for Google Slides", "",
           f"> {n:,} open-license icons from {ns} sets at {SITE}/icons. Each one pastes into Google Slides as native, editable "
           "shapes (Copy for Slides, then Cmd+V / Ctrl+V), or downloads as SVG. Several can be copied at once and land as a grid.", "",
           "## How to use an icon in Google Slides",
           "1. Open https://svgslid.es/icons and search (filters: style, type, license, set, collection).",
           "2. Click an icon, pick a color and size, press Copy for Slides. To copy several, tick them and press Copy N for Slides.",
           "3. Click the slide and press Cmd+V (Ctrl+V on Windows). The icon arrives as shapes you can recolor and resize.", "",
           "## Licenses",
           "- Sets under MIT, Apache 2.0, ISC, CC0, Unlicense, BSD, OFL or MPL: no credit needed on the slide.",
           "- Sets under CC BY 3.0 or 4.0: credit required. Each icon shows the exact credit line.",
           "- Logo sets: the license covers the drawing; the trademark belongs to its owner.",
           "- Left out: share-alike, noncommercial and GPL sets, animated icons, and icons that do not convert cleanly.", "",
           AGENT_NOTE,
           "## Questions"] + [f"### {q}\n{a}\n" for q, a in faq_hub(n, ns)] + ["", "## Sets"]
    out += [f"- [{s['name']}]({SITE}/icons/{s['prefix']}.md): {s['total']:,} icons, {s['license_title']}"
            f"{', credit required' if s['attribution'] else ''}" for s in sets]
    return md_response("\n".join(out) + "\n", "/icons")


@router.get("/icons/sets.md", include_in_schema=False)
def icons_sets_md():
    sets = _sets()
    out = ["# All icon sets", "", f"{len(sets)} open-license icon sets on svgslid.es. Every icon pastes into Google Slides as editable shapes.", "",
           "| Set | Icons | License | Credit | Collection | Page |", "|---|---|---|---|---|---|"]
    out += [f"| {s['name']} | {s['total']:,} | {s['license_title']} | {'required' if s['attribution'] else 'not needed'} | "
            f"{s['category'] or ''} | {SITE}/icons/{s['prefix']} |" for s in sets]
    return md_response("\n".join(out) + "\n", "/icons/sets")


@router.get("/icons/sets")
def icons_sets(request: Request):
    if wants_md(request):
        return icons_sets_md()
    sets = _sets()
    groups = {}
    for s in sets:
        groups.setdefault(s["category"] or "Other", []).append(s)
    body = ""
    for g in sorted(groups, key=lambda g: (g == "Archive / Unmaintained", g)):
        rows = "".join(f'<li><a href="/icons/{s["prefix"]}">{html.escape(s["name"])}</a> <span>{s["total"]:,} &middot; '
                       f'{html.escape(s["license_title"])}{" &middot; credit required" if s["attribution"] else ""}</span></li>'
                       for s in sorted(groups[g], key=lambda s: s["name"].lower()))
        body += f'<h2>{html.escape(g)}</h2><ul class="setlist">{rows}</ul>'
    cr, crld = crumbs(("All sets", None))
    main = (f'<div class="wrap">{cr}<h1>All icon sets</h1><p class="lede">{len(sets)} open-license icon sets, '
            f'grouped the way Iconify groups them. Every icon can be pasted into Google Slides as editable shapes.</p>{body}</div>')
    return page("All Icon Sets for Google Slides | SVG to Slides",
                f"{len(sets)} free icon sets for Google Slides with their licenses: Lucide, Material Symbols, Tabler, Phosphor, Fluent and more.",
                "/icons/sets", main, jsonld=[crld], md="/icons/sets.md")


def icon_set_md(s):
    con = db()
    styles = dict(con.execute("SELECT style, count(*) FROM icons WHERE prefix = ? GROUP BY 1", (s["prefix"],)).fetchall())
    names = [r[0] for r in con.execute("SELECT name FROM icons WHERE prefix = ? ORDER BY name LIMIT 1500", (s["prefix"],))]
    out = [f"# {s['name']} icons for Google Slides", "",
           f"> {s['total']:,} {s['name']} icons{' by ' + s['author'] if s['author'] else ''}, licensed {s['license_title']}"
           f"{' (' + s['license_url'] + ')' if s['license_url'] else ''}. Each pastes into Google Slides as editable shapes "
           f"from {SITE}/icons/{s['prefix']}, or downloads as SVG.", "",
           f"- Credit: {'required (CC BY). Use the credit line on each icon page.' if s['attribution'] else 'not needed on the slide.'}",
           f"- Collection: {s['category'] or 'n/a'}; colors: {'multicolor' if s['palette'] else 'single color, recolorable'}",
           "- Styles: " + ", ".join(f"{k} {v:,}" for k, v in sorted(styles.items(), key=lambda kv: -kv[1])),
           (f"- Logos: the license covers the drawings; the marks belong to their owners." if s["brand"] or s["category"] == "Logos" else ""), "",
           AGENT_NOTE, "## Questions"] + [f"### {q}\n{a}\n" for q, a in faq_set(s)]
    more = f" (first {len(names):,} of {s['total']:,}; search the rest with the API above using set={s['prefix']})" if s["total"] > len(names) else ""
    out += ["", f"## Icons{more}"] + [f"- [{n}]({SITE}/icons/{s['prefix']}/{n}.md)" for n in names]
    return md_response("\n".join(x for x in out if x is not None) + "\n", f"/icons/{s['prefix']}")


@router.get("/icons/{prefix}")
def icon_set(prefix: str, request: Request, page_: int = Query(0, alias="page", ge=0)):
    as_md = prefix.endswith(".md")
    s = _set(prefix[:-3] if as_md else prefix)
    if not s:
        return not_found()
    if as_md or wants_md(request):
        return icon_set_md(s)
    prefix = s["prefix"]
    res = _search("", prefix, "", "", "", "", "name", page_, SET_PAGE, False)
    if page_ and not res["items"]:
        return not_found()
    pages = (s["total"] + SET_PAGE - 1) // SET_PAGE
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="/icons/{prefix}{"?page=%d" % p if p else ""}"{cur if p == page_ else ""}>{p + 1}</a>'
                  for p in range(pages)) if pages > 1 else ""
    lic = (f'<a href="{html.escape(s["license_url"])}" rel="nofollow">{html.escape(s["license_title"])}</a>'
           if s["license_url"] else html.escape(s["license_title"]))
    by = (f' by <a href="{html.escape(s["author_url"])}" rel="nofollow">{html.escape(s["author"])}</a>' if s["author_url"]
          else f' by {html.escape(s["author"])}' if s["author"] else "")
    credit = ("<p class=\"note\"><b>Credit required.</b> This set is licensed " + lic +
              ". When you use an icon, credit it on the slide or in the deck: the icon page gives the exact line to copy.</p>") if s["attribution"] else ""
    brand = ("<p class=\"note\">These are logos and other marks. The license covers the drawings; the marks themselves belong to "
             "their owners, and using one can need the owner's permission.</p>") if s["brand"] or s["category"] == "Logos" else ""
    cr, crld = crumbs((s["name"], None))
    main = (f'<div class="wrap">{cr}<h1>{html.escape(s["name"])} icons for Google Slides</h1>'
            f'<p class="lede">{s["total"]:,} icons{by}, {lic}. Click any icon to copy it into Google Slides as editable shapes, '
            f'or download the SVG.</p>{credit}{brand}'
            + browser({"set": prefix}).replace("{GRID}", "".join(tile(i) for i in res["items"]))
            + (f'<nav class="pager" aria-label="Pages">{nav}</nav>' if nav else "") + '</div>')
    title = f"{s['name']} Icons for Google Slides ({s['total']:,} Free, Editable) | SVG to Slides"
    desc = (f"All {s['total']:,} {s['name']} icons, ready to paste into Google Slides as editable shapes. "
            f"Free under {s['license_title']}. Search, recolor, copy or download SVG.")
    faq = faq_set(s)
    main = main[:-len('</div>')] + faq_html(faq) + '</div>'
    canon = f"/icons/{prefix}" + (f"?page={page_}" if page_ else "")
    coll = {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{s['name']} icons for Google Slides",
            "url": f"{SITE}/icons/{prefix}", "description": desc, "license": s["license_url"] or None,
            "creator": {"@type": "Organization", "name": s["author"] or s["name"], **({"url": s["author_url"]} if s["author_url"] else {})},
            "isPartOf": {"@type": "CollectionPage", "name": "Free icons for Google Slides", "url": f"{SITE}/icons"},
            "mainEntity": {"@type": "ItemList", "numberOfItems": s["total"], "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/icons/{prefix}/{it['name']}", "name": it["name"]}
                for i, it in enumerate(res["items"][:50])]}}
    # Later pages of a set repeat its title and FAQ; let them pass links but keep page 1 as the one in search.
    robots = "noindex,follow" if page_ else "index,follow"
    return page(title, desc, canon, main, robots, jsonld=[crld, coll, faq_ld(faq)], md=f"/icons/{prefix}.md")


def _pretty(name):
    return re.sub(r"[-_]+", " ", name).strip().capitalize()


def icon_md(s, r, name):
    it = _item(r)
    pretty = _pretty(name)
    cats = [c for c in r["cats"].split("|") if c]
    svg = svg_text(r, "#000000")
    out = [f"# {pretty} icon ({s['name']})", "",
           f"> The {name} icon from {s['name']}{' by ' + s['author'] if s['author'] else ''}, licensed {s['license_title']}. "
           "Paste it into Google Slides as an editable shape, or download the SVG.", "",
           f"- Page: {SITE}/icons/{s['prefix']}/{name}",
           f"- SVG: {SITE}/icons/{s['prefix']}/{name}.svg (add ?color=RRGGBB to recolor)",
           f"- License: {s['license_title']}{' (' + s['license_url'] + ')' if s['license_url'] else ''}",
           f"- Credit: {'required' if s['attribution'] else 'not needed on the slide'}. Credit line: {credit_line(s, name)}",
           f"- Style: {it['style']}; type: {it['kind']}" + (f"; categories: {', '.join(cats)}" if cats else ""),
           ("- Logo: the license covers the drawing; the mark belongs to its owner." if it["kind"] == "brand" else ""), "",
           "## Use it in Google Slides",
           f"1. Open {SITE}/icons/{s['prefix']}/{name}.",
           "2. Pick a color and size, then press Copy for Slides.",
           "3. Click the slide and press Cmd+V (Ctrl+V on Windows). It arrives as native shapes.", "",
           "## SVG", "```svg", svg, "```"]
    return md_response("\n".join(x for x in out if x is not None) + "\n", f"/icons/{s['prefix']}/{name}")


@router.get("/icons/{prefix}/{name}")
def icon_page(prefix: str, name: str, request: Request):
    as_md = name.endswith(".md")
    if as_md:
        name = name[:-3]
    s = _set(prefix)
    if not s or name.endswith(".svg"):
        return not_found()
    try:
        r = _icon(prefix, name)
    except HTTPException:
        return not_found()
    if as_md or wants_md(request):
        return icon_md(s, r, name)
    it = _item(r)
    con = db()
    same = con.execute("SELECT i.prefix, i.name, i.w, i.h, i.l, i.t, i.body, i.style, i.kind, s.attribution FROM icons i "
                       "JOIN sets s ON s.prefix = i.prefix WHERE i.name = ? AND i.prefix != ? ORDER BY s.rank LIMIT 24",
                       (name, prefix)).fetchall()
    near = con.execute("SELECT i.prefix, i.name, i.w, i.h, i.l, i.t, i.body, i.style, i.kind, s.attribution FROM icons i "
                       "JOIN sets s ON s.prefix = i.prefix WHERE i.prefix = ? AND i.id BETWEEN ? AND ? AND i.id != ? LIMIT 24",
                       (prefix, r["id"] - 12, r["id"] + 12, r["id"])).fetchall()
    pretty = _pretty(name)
    credit = credit_line(s, name)
    vb = " ".join(str(v) for v in it["vb"])
    cats = [c for c in r["cats"].split("|") if c]
    lic = (f'<a href="{html.escape(s["license_url"])}" rel="nofollow">{html.escape(s["license_title"])}</a>'
           if s["license_url"] else html.escape(s["license_title"]))
    brand = ('<p class="note">This is a logo or other mark. The license covers the drawing; the mark belongs to its owner, '
             'and using it can need the owner\'s permission.</p>') if it["kind"] == "brand" else ""
    cr, crld = crumbs((s["name"], f"/icons/{prefix}"), (name, None))
    main = (f'<div class="wrap">{cr}<div class="ipage" data-k="{html.escape(prefix)}:{html.escape(name)}">'
            f'<div class="ipv"><svg viewBox="{vb}" role="img" aria-label="{html.escape(pretty)} icon">{it["body"]}</svg></div>'
            f'<div class="ipd"><h1>{html.escape(pretty)} icon</h1>'
            f'<p class="lede">From <a href="/icons/{prefix}">{html.escape(s["name"])}</a>{" by " + html.escape(s["author"]) if s["author"] else ""}. '
            f'License: {lic}.{" Credit required." if s["attribution"] else ""}</p>'
            '<div id="ipactions" class="ipactions"></div>'
            f'<p class="credit"><span>Credit line</span><code id="credit">{html.escape(credit)}</code></p>{brand}'
            f'<p class="how">Copy for Slides puts the icon on your clipboard as Google Slides shapes. Click your slide and press '
            'Cmd+V (Ctrl+V on Windows). <a href="/docs">More about editing shapes</a>.</p>'
            f'<noscript><p><a href="/icons/{prefix}/{name}.svg?download=1" rel="nofollow">Download SVG</a></p></noscript>'
            + (f'<p class="meta">Categories: {html.escape(", ".join(cats))}.</p>' if cats else "") + '</div></div>'
            + (f'<section><h2>{html.escape(pretty)} in other sets</h2><div class="ib-grid sm">{"".join(tile(_item(x), False) for x in same)}</div></section>' if same else "")
            + (f'<section><h2>More from {html.escape(s["name"])}</h2><div class="ib-grid sm">{"".join(tile(_item(x), False) for x in near)}</div></section>' if near else "")
            + f'<p><a href="/icons?q={html.escape(name.replace("-", " "))}">Search for more {html.escape(pretty.lower())} icons &rarr;</a></p></div>')
    robots = "index,follow" if s["featured"] else "noindex,follow"
    ld = [crld, {"@context": "https://schema.org", "@type": "ImageObject", "name": f"{pretty} icon ({s['name']})",
                 "contentUrl": f"{SITE}/icons/{prefix}/{name}.svg", "encodingFormat": "image/svg+xml",
                 "license": s["license_url"] or None, "acquireLicensePage": f"{SITE}/icons/{prefix}/{name}",
                 "creditText": credit, "creator": {"@type": "Organization", "name": s["author"] or s["name"]},
                 "copyrightNotice": s["author"] or s["name"], "thumbnailUrl": f"{SITE}/icons/{prefix}/{name}.svg",
                 "description": f"{pretty} icon from {s['name']}, free under {s['license_title']}, ready to paste into Google Slides.",
                 "keywords": ", ".join([name.replace("-", " "), s["name"], it["style"], it["kind"]] + cats),
                 "isPartOf": {"@type": "CollectionPage", "name": f"{s['name']} icons for Google Slides", "url": f"{SITE}/icons/{prefix}"}}]
    title = f"{pretty} Icon ({s['name']}) for Google Slides, Free SVG | SVG to Slides"
    desc = (f"{pretty} icon from {s['name']}, free under {s['license_title']}. Copy it into Google Slides as an editable "
            "shape, recolor it, or download the SVG.")
    return page(title, desc, f"/icons/{prefix}/{name}", main, robots, ld, md=f"/icons/{prefix}/{name}.md")


# ---------------------------------------------------------------- sitemaps

@lru_cache(maxsize=1)
def _sitemap_keys():
    return [(r[0], r[1]) for r in db().execute(
        "SELECT i.prefix, i.name FROM icons i JOIN sets s ON s.prefix = i.prefix WHERE s.featured = 1 ORDER BY s.rank, i.name")]


@router.get("/sitemap-icons.xml", include_in_schema=False)
def sitemap_index():
    n = (len(_sitemap_keys()) + SITEMAP_CHUNK - 1) // SITEMAP_CHUNK
    locs = [f"{SITE}/sitemap-icons-sets.xml"] + [f"{SITE}/sitemap-icons-{i + 1}.xml" for i in range(n)]
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           + "".join(f"<sitemap><loc>{u}</loc></sitemap>" for u in locs) + "</sitemapindex>")
    return Response(xml, media_type="application/xml")


@router.get("/sitemap-icons-sets.xml", include_in_schema=False)
def sitemap_sets():
    urls = [f"{SITE}/icons", f"{SITE}/icons/sets"]
    for s in _sets():
        urls.append(f"{SITE}/icons/{s['prefix']}")  # later pages are noindex; their icons are listed in the icon sitemaps
    return Response(_urlset(urls), media_type="application/xml")


@router.get("/sitemap-icons-{n}.xml", include_in_schema=False)
def sitemap_chunk(n: int):
    keys = _sitemap_keys()[(n - 1) * SITEMAP_CHUNK: n * SITEMAP_CHUNK]
    if n < 1 or not keys:
        raise HTTPException(404)
    return Response(_urlset(f"{SITE}/icons/{p}/{html.escape(k)}" for p, k in keys), media_type="application/xml")


def _urlset(urls):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")
