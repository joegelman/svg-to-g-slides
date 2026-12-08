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
    "money dollar currency cash payment", "heart like love favorite", "star rating favourite",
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


def _filters(set_=None, style=None, kind=None, licence=None, collection=None):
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
    if licence == "no-credit":
        where.append("s.attribution = 0")
    elif licence == "credit":
        where.append("s.attribution = 1")
    if collection:
        where.append("s.category = ?"); args.append(collection)
    return where, args


@lru_cache(maxsize=2048)
def _search(q, set_, style, kind, licence, collection, sort, page, limit, facets):
    con = db()
    fq = fts_query(q)
    where, args = _filters(set_, style, kind, licence, collection)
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
                              None if name == "credit" else licence, None if name == "collection" else collection)
            fws = "".join(" AND " + c for c in fw)
            fc[name] = {str(k): n for k, n in con.execute(
                f"SELECT {col}, count(*) {base}{fws} GROUP BY 1 ORDER BY 2 DESC LIMIT 30", bargs + fa)}
        fw, fa = _filters(None, style, kind, licence, collection)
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
def api_search(q: str = "", set: str = "", style: str = "", kind: str = "", licence: str = "",
               collection: str = "", sort: str = "", page: int = Query(0, ge=0, le=400),
               limit: int = Query(PAGE, ge=1, le=200), facets: int = 1):
    res = _search(q.strip()[:80], set, style, kind, licence, collection[:60], sort, page, limit, bool(facets))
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
    return JSONResponse([{k: s[k] for k in ("prefix", "name", "total", "license", "license_title", "attribution",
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
    sz = f' width="{size}" height="{round(size * h / w, 2)}"' if size else f' width="{w}" height="{h}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"{sz} '
            f'viewBox="{r["l"]} {r["t"]} {w} {h}">{body}</svg>')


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


# ---------------------------------------------------------------- pages

def _shell():
    return SHELL.read_text()


def page(title, desc, canonical, main, robots="index,follow", jsonld=None):
    t = _shell()
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j)}</script>' for j in (jsonld or []))
    for k, v in (("{{TITLE}}", html.escape(title)), ("{{DESC}}", html.escape(desc)),
                 ("{{CANONICAL}}", SITE + canonical), ("{{ROBOTS}}", robots), ("{{JSONLD}}", ld), ("{{MAIN}}", main)):
        t = t.replace(k, v)
    return HTMLResponse(t, headers={"Cache-Control": "public, max-age=3600"})


def tile(it):
    vb = " ".join(str(v) for v in it["vb"])
    n = html.escape(it["name"]); p = html.escape(it["set"])
    return (f'<a class="ic" href="/icons/{p}/{n}" data-k="{p}:{n}" title="{n} ({p})">'
            f'<svg viewBox="{vb}" aria-hidden="true">{it["body"]}</svg><span>{n}</span></a>')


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
            f'<p class="lede">{n:,} open-licence icons from {ns} sets. Click one, press Copy for Slides, then paste into your deck '
            'with Cmd+V (Ctrl+V on Windows). It lands as shapes you can recolour and resize, with no extension and no account.</p>'
            + f'<nav class="setstrip" aria-label="Popular sets">{chips}<a href="/icons/sets">All {ns} sets &rarr;</a></nav>'
            + browser({}).replace("{GRID}", "".join(tile(i) for i in first["items"])) + '</div>')
    robots = "noindex,follow" if request.url.query else "index,follow"
    ld = [crld, {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Free icons for Google Slides",
                 "url": SITE + "/icons"}]
    return page("Free Icons for Google Slides (550,000+, Editable) | SVG to Slides",
                f"Search {n:,} free icons and logos and paste them into Google Slides as editable shapes. "
                "Lucide, Material, Tabler, Phosphor, brand logos, emoji and more.", "/icons", main, robots, ld)


@router.get("/icons/sets")
def icons_sets():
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
    main = (f'<div class="wrap">{cr}<h1>All icon sets</h1><p class="lede">{len(sets)} open-licence icon sets, '
            f'grouped the way Iconify groups them. Every icon can be pasted into Google Slides as editable shapes.</p>{body}</div>')
    return page("All Icon Sets for Google Slides | SVG to Slides",
                f"{len(sets)} free icon sets for Google Slides with their licences: Lucide, Material Symbols, Tabler, Phosphor, Fluent and more.",
                "/icons/sets", main, jsonld=[crld])


@router.get("/icons/{prefix}")
def icon_set(prefix: str, page_: int = Query(0, alias="page", ge=0)):
    s = _set(prefix)
    if not s:
        return not_found()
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
    brand = ("<p class=\"note\">These are logos and other marks. The licence covers the drawings; the marks themselves belong to "
             "their owners, and using one can need the owner's permission.</p>") if s["brand"] or s["category"] == "Logos" else ""
    cr, crld = crumbs((s["name"], None))
    main = (f'<div class="wrap">{cr}<h1>{html.escape(s["name"])} icons for Google Slides</h1>'
            f'<p class="lede">{s["total"]:,} icons{by}, {lic}. Click any icon to copy it into Google Slides as editable shapes, '
            f'or download the SVG.</p>{credit}{brand}'
            + browser({"set": prefix}).replace("{GRID}", "".join(tile(i) for i in res["items"]))
            + (f'<nav class="pager" aria-label="Pages">{nav}</nav>' if nav else "") + '</div>')
    title = f"{s['name']} Icons for Google Slides ({s['total']:,} Free, Editable) | SVG to Slides"
    desc = (f"All {s['total']:,} {s['name']} icons, ready to paste into Google Slides as editable shapes. "
            f"Free under {s['license_title']}. Search, recolour, copy or download SVG.")
    canon = f"/icons/{prefix}" + (f"?page={page_}" if page_ else "")
    return page(title, desc, canon, main, jsonld=[crld])


def _pretty(name):
    return re.sub(r"[-_]+", " ", name).strip().capitalize()


@router.get("/icons/{prefix}/{name}")
def icon_page(prefix: str, name: str):
    s = _set(prefix)
    if not s or name.endswith(".svg"):
        return not_found()
    try:
        r = _icon(prefix, name)
    except HTTPException:
        return not_found()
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
    brand = ('<p class="note">This is a logo or other mark. The licence covers the drawing; the mark belongs to its owner, '
             'and using it can need the owner\'s permission.</p>') if it["kind"] == "brand" else ""
    cr, crld = crumbs((s["name"], f"/icons/{prefix}"), (name, None))
    main = (f'<div class="wrap">{cr}<div class="ipage" data-k="{html.escape(prefix)}:{html.escape(name)}">'
            f'<div class="ipv"><svg viewBox="{vb}" role="img" aria-label="{html.escape(pretty)} icon">{it["body"]}</svg></div>'
            f'<div class="ipd"><h1>{html.escape(pretty)} icon</h1>'
            f'<p class="lede">From <a href="/icons/{prefix}">{html.escape(s["name"])}</a>{" by " + html.escape(s["author"]) if s["author"] else ""}. '
            f'Licence: {lic}.{" Credit required." if s["attribution"] else ""}</p>'
            '<div id="ipactions" class="ipactions"></div>'
            f'<p class="credit"><span>Credit line</span><code id="credit">{html.escape(credit)}</code></p>{brand}'
            f'<p class="how">Copy for Slides puts the icon on your clipboard as Google Slides shapes. Click your slide and press '
            'Cmd+V (Ctrl+V on Windows). <a href="/docs">More about editing shapes</a>.</p>'
            f'<noscript><p><a href="/icons/{prefix}/{name}.svg?download=1" rel="nofollow">Download SVG</a></p></noscript>'
            + (f'<p class="meta">Categories: {html.escape(", ".join(cats))}.</p>' if cats else "") + '</div></div>'
            + (f'<section><h2>{html.escape(pretty)} in other sets</h2><div class="ib-grid sm">{"".join(tile(_item(x)) for x in same)}</div></section>' if same else "")
            + (f'<section><h2>More from {html.escape(s["name"])}</h2><div class="ib-grid sm">{"".join(tile(_item(x)) for x in near)}</div></section>' if near else "")
            + f'<p><a href="/icons?q={html.escape(name.replace("-", " "))}">Search for more {html.escape(pretty.lower())} icons &rarr;</a></p></div>')
    robots = "index,follow" if s["featured"] else "noindex,follow"
    ld = [crld, {"@context": "https://schema.org", "@type": "ImageObject", "name": f"{pretty} icon ({s['name']})",
                 "contentUrl": f"{SITE}/icons/{prefix}/{name}.svg", "encodingFormat": "image/svg+xml",
                 "license": s["license_url"] or None, "acquireLicensePage": f"{SITE}/icons/{prefix}/{name}",
                 "creditText": credit, "creator": {"@type": "Organization", "name": s["author"] or s["name"]},
                 "copyrightNotice": s["author"] or s["name"]}]
    title = f"{pretty} Icon ({s['name']}) for Google Slides, Free SVG | SVG to Slides"
    desc = (f"{pretty} icon from {s['name']}, free under {s['license_title']}. Copy it into Google Slides as an editable "
            "shape, recolour it, or download the SVG.")
    return page(title, desc, f"/icons/{prefix}/{name}", main, robots, ld)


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
        pages = (s["total"] + SET_PAGE - 1) // SET_PAGE
        urls += [f"{SITE}/icons/{s['prefix']}" + (f"?page={p}" if p else "") for p in range(pages)]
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
