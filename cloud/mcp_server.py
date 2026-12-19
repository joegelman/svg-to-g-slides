"""MCP server at https://svgslid.es/mcp, and the /copy page its links open.

Streamable HTTP, stateless: every POST carries one JSON-RPC message (or a batch) and gets a JSON
reply; no session, no event stream. The tool catalog is shared with the local server in mcp/
(mcp/tools.json, copied next to this file in the image). Icon tools read the icon database
directly (icons.py). Nothing here writes to a user's deck: shapes reach Google Slides through the
user's clipboard, from the /copy page or from the local server.

    POST /mcp                         JSON-RPC: initialize, ping, tools/list, tools/call
    GET  /mcp                         a page about the server (browsers); 405 for event-stream clients
    GET  /copy?icons=a:b,c:d&color=0066ff&size=m#svg=<deflate-raw, base64url>&svg=...
    GET  /.well-known/ard.json        Agentic Resource Discovery manifest
    GET  /.well-known/mcp/server-card.json
"""
import base64
import html
import ipaddress
import json
import re
import socket
import tempfile
import urllib.parse
import urllib.request
import zlib
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

import icons

router = APIRouter()
HERE = Path(__file__).parent
SITE = "https://svgslid.es"
VERSION = "1.0.0"
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
MAX_ITEMS, MAX_FILE_ITEMS = 48, 25
MAX_SVG_BYTES = 2_000_000
MAX_FRAGMENT = 60_000  # characters of #svg=... a link may carry
SIZES = {"small": "s", "medium": "m", "large": "l"}
HEX = re.compile(r"^#?([0-9a-fA-F]{6})$")
ICON_ID = re.compile(r"^(?:https?://[^/]+)?/?(?:icons/)?([a-z0-9][a-z0-9-]*)[:/]([a-z0-9][a-z0-9_.-]*?)(?:\.svg|\.md)?$")


# ---------------------------------------------------------------- catalog

def _catalog_path():
    for p in (HERE / "mcp_tools.json", HERE.parent / "mcp" / "tools.json"):
        if p.is_file():
            return p
    raise FileNotFoundError("mcp tools.json not found")


def _resolve(node, defs, surface):
    if isinstance(node, dict):
        if "$ref" in node:
            return _resolve(defs[node["$ref"].split("/")[-1]], defs, surface)
        out = {}
        for k, v in node.items():
            if k == "properties":
                v = {pk: pv for pk, pv in v.items() if not (surface == "remote" and isinstance(pv, dict) and pv.get("x-local"))}
            out[k] = _resolve(v, defs, surface)
        out.pop("x-local", None)
        return out
    if isinstance(node, list):
        return [_resolve(x, defs, surface) for x in node]
    return node


@lru_cache(maxsize=1)
def _raw():
    return json.loads(_catalog_path().read_text())


@lru_cache(maxsize=1)
def catalog():
    raw = _raw()
    tools = []
    for spec in raw["tools"]:
        if "remote" not in spec["surfaces"]:
            continue
        t = _resolve({k: v for k, v in spec.items() if k not in ("surfaces", "preview")}, raw["definitions"], "remote")
        if spec.get("preview"):
            t["_meta"] = {"ui": {"resourceUri": raw["ui"]["uri"]}}
        tools.append(t)
    return raw["server"], tools


# MCP Apps (modelcontextprotocol/ext-apps): hosts that support it render this page under
# search_icons, get_icon and copy_for_slides_link results. Others ignore it.
UI_MIME = "text/html;profile=mcp-app"


@lru_cache(maxsize=1)
def ui_resource():
    ui = _raw()["ui"]
    name = Path(ui["file"]).name
    for p in (HERE / "mcp_ui" / name, HERE.parent / "mcp" / ui["file"]):
        if p.is_file():
            html_text = p.read_text()
            break
    else:
        raise FileNotFoundError(ui["file"])
    entry = {"uri": ui["uri"], "name": ui["name"], "description": ui["description"], "mimeType": UI_MIME}
    content = {"uri": ui["uri"], "mimeType": UI_MIME, "text": html_text, "_meta": {"ui": ui["meta"]}}
    return entry, content


PREVIEW_KEY = "svgslid.es/preview"


def _preview_icon(r, s=None):
    """One icon for the preview: the body and box the view draws, kept out of the model's context."""
    it = icons._item(r)
    s = s or icons._set(it["set"])
    return {"id": f"{it['set']}:{it['name']}", "set": it["set"], "name": it["name"], "vb": it["vb"], "body": it["body"],
            "style": it["style"], "kind": it["kind"], "credit_required": it["credit"],
            "credit_line": icons.credit_line(s, it["name"]) if s and it["credit"] else None,
            "page": f"{SITE}/icons/{it['set']}/{it['name']}"}


# ---------------------------------------------------------------- the presentation-reasoning skill

SKILL_URI = "skill://presentation-reasoning/"
PROMPT = {
    "name": "presentation-reasoning",
    "title": "Plan a deck as an argument",
    "description": "Compile source material into an evidence-grounded argument (contract, SCQA, pyramid, slides) "
                   "as a deck object for check_deck and build_deck.",
    "arguments": [
        {"name": "material", "description": "Source material, notes or a description of what the deck must do", "required": True},
        {"name": "audience", "description": "Who it's for and what they already know", "required": False},
        {"name": "theme_url", "description": "A website to take the theme from", "required": False},
        {"name": "mode", "description": "outline, spec, render or audit (default render)", "required": False},
    ],
}


@lru_cache(maxsize=1)
def skill_resources():
    from deck import canonical as K
    out = {}
    for part, fname in SKILL_PARTS.items():
        uri = SKILL_URI + fname
        mime = "application/schema+json" if fname.endswith(".json") else "text/markdown"
        out[uri] = ({"uri": uri, "name": f"presentation-reasoning/{fname}", "mimeType": mime,
                     "description": {"skill": "How to reason a deck into an argument (Minto pyramid, adapted)",
                                     "reference": "Framework router and repair patterns",
                                     "schema": "The deck object check_deck and build_deck take"}[part]},
                    {"uri": uri, "mimeType": mime, "text": K.skill_text(part)})
    return out


def prompt_messages(args):
    from deck import canonical as K
    mode = args.get("mode") or "render"
    task = [f"Mode: {mode}."]
    if args.get("audience"):
        task.append(f"Audience: {args['audience']}.")
    if args.get("theme_url"):
        task.append(f"Theme: call infer_theme with url {args['theme_url']} and show the user the theme first.")
    task.append("Follow the skill below. Produce the deck object (deck.schema.json), run check_deck and repair until no "
                "gate it can check fails, then " + ("call build_deck with deck and the theme, and report the validation it returns."
                                                     if mode == "render" else "return the deck object."))
    task.append("Material:\n" + str(args.get("material") or ""))
    text = "\n".join(task) + "\n\n===== SKILL.md =====\n" + K.skill_text("skill") + "\n\n===== REFERENCE.md =====\n" + \
        K.skill_text("reference") + "\n\n===== Renderer =====\n" + ADAPTER_NOTE
    return {"description": PROMPT["description"],
            "messages": [{"role": "user", "content": {"type": "text", "text": text}},
                         {"role": "user", "content": {"type": "resource", "resource": skill_resources()[SKILL_URI + "deck.schema.json"][1]}}]}


# ---------------------------------------------------------------- helpers

class ToolError(Exception):
    """A problem with the request the model can fix; returned as an isError result."""


def _color(c):
    if not c:
        return None
    m = HEX.match(c.strip())
    if not m:
        raise ToolError(f"color must be a hex color like #0066FF, not {c!r}")
    return "#" + m.group(1).upper()


def _icon_id(s):
    m = ICON_ID.match((s or "").strip().lower())
    if not m:
        raise ToolError(f"{s!r} is not an icon id. Use set:name as search_icons returns it, e.g. lucide:house.")
    return m.group(1), m.group(2)


def _row(prefix, name):
    try:
        return icons._icon(prefix, name)
    except Exception:
        raise ToolError(f"No icon {prefix}:{name}. Search for it with search_icons.")


def _check_host(host):
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        raise ToolError(f"Could not resolve {host}")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if not ip.is_global:
            raise ToolError(f"{host} is not a public address")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch_svg(url):
    """GET a public SVG. Only http(s), only public addresses (checked again on every redirect)."""
    for _ in range(4):
        u = urllib.parse.urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise ToolError(f"Only http(s) URLs can be fetched: {url}")
        _check_host(u.hostname)
        req = urllib.request.Request(url, headers={"User-Agent": "svgslid.es MCP (+https://svgslid.es/mcp)", "Accept": "image/svg+xml,*/*;q=0.5"})
        opener = urllib.request.build_opener(_NoRedirect)
        try:
            with opener.open(req, timeout=10) as r:
                data = r.read(MAX_SVG_BYTES + 1)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"])
                continue
            raise ToolError(f"{url} returned HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise ToolError(f"Could not fetch {url}: {getattr(e, 'reason', e)}")
        if len(data) > MAX_SVG_BYTES:
            raise ToolError(f"{url} is larger than 2 MB")
        text = data.decode("utf-8", "replace")
        if "<svg" not in text[:4096].lower() and "<svg" not in text.lower():
            raise ToolError(f"{url} is not an SVG file")
        return text
    raise ToolError(f"Too many redirects: {url}")


def _svg_markup(s):
    if not isinstance(s, str) or "<svg" not in s.lower():
        raise ToolError("Each svg item must be SVG markup starting with <svg (or an <?xml prolog).")
    if len(s.encode()) > MAX_SVG_BYTES:
        raise ToolError("An svg item is larger than 2 MB")
    return s


def _collect(args, max_items=MAX_ITEMS):
    """Icons, SVG markup and fetched URLs from a tool call, in that order."""
    ids = [_icon_id(i) for i in (args.get("icons") or [])]
    svgs = [_svg_markup(s) for s in (args.get("svg") or [])]
    svgs += [fetch_svg(u) for u in (args.get("urls") or [])]
    if args.get("files"):
        raise ToolError("files are paths on the user's computer; this server can't read them. Pass the SVG markup in svg instead.")
    if not ids and not svgs:
        raise ToolError("Give at least one of icons, svg or urls.")
    if len(ids) + len(svgs) > max_items:
        raise ToolError(f"Up to {max_items} items at a time.")
    for p, n in ids:
        _row(p, n)
    return ids, svgs


def _b64url(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def deflate_raw(text):
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return c.compress(text.encode()) + c.flush()


def copy_link(ids, svgs, color=None, size=None, size_pt=None):
    q = {}
    if ids:
        q["icons"] = ",".join(f"{p}:{n}" for p, n in ids)
    if color:
        q["color"] = color.lstrip("#").lower()
    if size_pt:
        q["size"] = f"{float(size_pt):g}"
    elif size:
        q["size"] = SIZES.get(size, "m")
    url = f"{SITE}/copy" + ("?" + urllib.parse.urlencode(q, safe=":,") if q else "")
    if svgs:
        frag = "&".join("svg=" + _b64url(deflate_raw(s)) for s in svgs)
        if len(frag) > MAX_FRAGMENT:
            raise ToolError("These SVGs are too large to carry in a link. Use make_slides_file, or the local server's copy_for_slides.")
        url += "#" + frag
    return url


def _credits(ids):
    out = []
    for p, n in ids:
        s = icons._set(p)
        if s and s["attribution"]:
            out.append(icons.credit_line(s, n))
    return out


# ---------------------------------------------------------------- tools

def t_search_icons(a):
    q = (a.get("query") or "").strip()[:80]
    limit = max(1, min(int(a.get("limit") or 20), 50))
    page = max(0, min(int(a.get("page") or 0), 400))
    style = a.get("style") or ""
    kind = a.get("kind") or ""
    res = icons._search(q, a.get("set") or "", style if style in icons.STYLES else "", kind if kind in icons.KINDS else "",
                        "no-credit" if a.get("credit_free") else "", "", "", page, limit, False)
    items = [{"id": f"{i['set']}:{i['name']}", "name": i["name"], "set": i["set"], "style": i["style"], "kind": i["kind"],
              "credit_required": i["credit"], "page": f"{SITE}/icons/{i['set']}/{i['name']}",
              "svg": f"{SITE}/icons/{i['set']}/{i['name']}.svg"} for i in res["items"]]
    head = (f"{res['total']:,} icons match {q!r}" if q else f"{res['total']:,} icons") + \
           (f" (page {page}, showing {len(items)})" if items else "")
    lines = [head] + [f"- {i['id']} · {i['style']} {i['kind']}{' · credit required' if i['credit_required'] else ''}" for i in items]
    if items:
        lines.append("Use the ids with get_icon, copy_for_slides_link or make_slides_file.")
    sets = {}
    prev = []
    for i in res["items"]:
        s = sets.setdefault(i["set"], icons._set(i["set"]))
        prev.append({"id": f"{i['set']}:{i['name']}", "set": i["set"], "name": i["name"], "vb": i["vb"], "body": i["body"],
                     "style": i["style"], "kind": i["kind"], "credit_required": i["credit"],
                     "credit_line": icons.credit_line(s, i["name"]) if s and i["credit"] else None,
                     "page": f"{SITE}/icons/{i['set']}/{i['name']}"})
    title = f"{res['total']:,} icons match “{q}”" if q else f"{res['total']:,} icons"
    sub = (f"showing {len(prev)}" if res["total"] > len(prev) else "") + (f", page {page}" if page else "")
    meta = {PREVIEW_KEY: {"mode": "search", "title": title, "sub": sub, "icons": prev, "svgs": []}}
    return "\n".join(lines), {"total": res["total"], "page": page, "results": items}, meta


def t_get_icon(a):
    p, n = _icon_id(a.get("icon"))
    r = _row(p, n)
    s = icons._set(p)
    color = _color(a.get("color")) or "#000000"
    svg = icons.svg_text(r, color)
    it = icons._item(r)
    data = {"id": f"{p}:{n}", "name": n, "set": p, "set_name": s["name"], "style": it["style"], "kind": it["kind"],
            "author": s["author"], "license": s["license_title"], "license_url": s["license_url"],
            "credit_required": bool(s["attribution"]), "credit_line": icons.credit_line(s, n),
            "page": f"{SITE}/icons/{p}/{n}", "svg_url": f"{SITE}/icons/{p}/{n}.svg" + (f"?color={color[1:]}" if color != "#000000" else ""),
            "copy_for_slides_link": copy_link([(p, n)], [], color if color != "#000000" else None), "svg": svg}
    text = (f"{p}:{n} from {s['name']}{' by ' + s['author'] if s['author'] else ''}, {s['license_title']}. "
            + ("Credit required: " + data["credit_line"] if data["credit_required"] else "No credit needed on the slide.")
            + ("\nThis is a logo; the mark belongs to its owner." if it["kind"] == "brand" else "")
            + f"\nPage: {data['page']}\nCopy for Slides: {data['copy_for_slides_link']}\n\n{svg}")
    meta = {PREVIEW_KEY: {"mode": "icon", "title": f"{p}:{n}", "sub": f"{s['name']} · {s['license_title']}",
                          "icons": [_preview_icon(r, s)], "svgs": [], "color": color if color != "#000000" else None}}
    return text, data, meta


def t_list_icon_sets(a):
    q = (a.get("query") or "").strip().lower()
    coll = (a.get("collection") or "").strip().lower()
    limit = max(1, min(int(a.get("limit") or 60), 300))
    out = []
    for s in icons._sets():
        if q and q not in s["name"].lower() and q not in s["prefix"]:
            continue
        if coll and coll != (s["category"] or "").lower():
            continue
        if a.get("credit_free") and s["attribution"]:
            continue
        if a.get("featured_only") and not s["featured"]:
            continue
        out.append({"prefix": s["prefix"], "name": s["name"], "icons": s["total"], "license": s["license_title"],
                    "credit_required": bool(s["attribution"]), "collection": s["category"] or "", "colors": "multicolor" if s["palette"] else "single",
                    "featured": bool(s["featured"]), "page": f"{SITE}/icons/{s['prefix']}"})
    total = len(out)
    out = out[:limit]
    lines = [f"{total} sets" + (f" (showing {len(out)})" if total > len(out) else "")]
    lines += [f"- {s['prefix']}: {s['name']}, {s['icons']:,} icons, {s['license']}{', credit required' if s['credit_required'] else ''}"
              f"{', ' + s['collection'] if s['collection'] else ''}" for s in out]
    return "\n".join(lines), {"total": total, "sets": out}


def t_copy_for_slides_link(a):
    ids, svgs = _collect(a)
    color = _color(a.get("color"))
    size = a.get("size") if a.get("size") in SIZES else None
    url = copy_link(ids, svgs, color, size, a.get("size_pt"))
    n = len(ids) + len(svgs)
    credits = _credits(ids)
    text = (f"Copy for Slides link for {n} item{'s' if n != 1 else ''}:\n{url}\n\n"
            "Open it in a desktop browser, click Copy for Slides, then click a slide in Google Slides and press Cmd+V (Ctrl+V on Windows)."
            + (" Several items land as a grid." if n > 1 else "")
            + ("\nCredit lines to add to the deck:\n" + "\n".join(credits) if credits else ""))
    prev_svgs = [{"label": f"SVG {i + 1}", "svg": s} for i, s in enumerate(svgs) if len(s) <= 300_000]
    meta = {PREVIEW_KEY: {"mode": "copy", "title": f"{n} item{'s' if n != 1 else ''} for Google Slides", "sub": "",
                          "icons": [_preview_icon(_row(p, nm)) for p, nm in ids], "svgs": prev_svgs,
                          "color": color, "size": size or ("medium" if not svgs else "large"), "link": url}}
    return text, {"url": url, "count": n, "credit_lines": credits}, meta


def t_make_slides_file(a):
    from svg_to_slides import convert
    from drive import upload_and_share
    ids, svgs = _collect(a, MAX_FILE_ITEMS)
    color = _color(a.get("color")) or "#000000"
    title = re.sub(r"[^A-Za-z0-9 ._-]+", "", (a.get("title") or "").strip())[:80].strip(" .")
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, (p, n) in enumerate(ids):
            f = Path(tmp) / f"{i + 1:02d}-{p}-{n}.svg"
            f.write_text(icons.svg_text(_row(p, n), color))
            paths.append(str(f))
        for j, s in enumerate(svgs):
            f = Path(tmp) / f"{len(ids) + j + 1:02d}-svg.svg"
            f.write_text(s.replace("currentColor", color))
            paths.append(str(f))
        try:
            out = convert(paths, out_dir=tmp)
        except Exception as e:
            raise ToolError(f"Conversion failed: {e}")
        if out is None or not out.exists():
            raise ToolError("Conversion failed.")
        if title:
            out = out.rename(out.with_name(title + ".pptx"))
        link = upload_and_share(out)
    credits = _credits(ids)
    n = len(paths)
    text = (f"Made a {n}-slide file: {link}\nIt opens in Google Slides; every path is an editable shape. "
            "The link works for 7 days. To keep the file, open it and choose File > Make a copy."
            + ("\nCredit lines to add to the deck:\n" + "\n".join(credits) if credits else ""))
    return text, {"link": link, "slides": n, "retention_days": 7, "credit_lines": credits}


@lru_cache(maxsize=1)
def _help_index():
    try:
        s = (HERE / "static" / "webmcp.js").read_text()
        return json.loads(re.search(r"var IDX=(\[.*?\]);\n", s, re.S).group(1))
    except (OSError, AttributeError, ValueError):
        return []


def _words(x):
    return re.findall(r"[a-z0-9]+", str(x or "").lower())


def t_search_help(a):
    # Same scoring as the site's WebMCP search_svg_to_slides_help.
    w = [x for x in _words(a.get("query")) if len(x) > 1]
    n = max(1, min(int(a.get("limit") or 5), 10))
    scored = []
    for it in _help_index():
        t, s = " ".join(_words(it["t"])), " ".join(_words(it["s"]))
        sc = sum((3 if x in t else 0) + (1 if x in s else 0) for x in w)
        if sc:
            scored.append((sc, it))
    scored.sort(key=lambda r: -r[0])
    res = [{"title": it["t"], "url": it["u"], "summary": it["s"]} for _sc, it in scored[:n]]
    text = "\n\n".join(f"{r['title']}\n{r['url']}\n{r['summary']}" for r in res) or "No matching pages. Try other words, or see https://svgslid.es/docs."
    return text, {"results": res}


def _deck():
    """The theme library (deck/), next to this file in the image and at the repo root in development."""
    import sys
    for p in (HERE, HERE.parent):
        if (p / "deck" / "theme.py").is_file() and str(p) not in sys.path:
            sys.path.insert(0, str(p))
    from deck import fonts as F, infer as I, theme as T
    from deck.web import FetchError
    return F, I, T, FetchError


def t_infer_theme(a):
    F, I, T, FetchError = _deck()
    partial = {}
    if a.get("colors"):
        if not isinstance(a["colors"], dict):
            raise ToolError("colors must be an object of role → CSS color, e.g. {\"accent1\": \"#FF5A5F\"}")
        roles = set(T.ROLES)
        bad = [k for k in a["colors"] if k not in roles]
        if bad:
            raise ToolError(f"Unknown color roles: {', '.join(bad)}. Use {', '.join(T.ROLES)}.")
        partial["colors"] = dict(a["colors"])
    fonts = {}
    if a.get("heading_font"):
        fonts["heading"] = str(a["heading_font"])
    if a.get("body_font"):
        fonts["body"] = str(a["body_font"])
    if fonts:
        partial["fonts"] = fonts
    if a.get("type_ratio"):
        partial["type"] = {"ratio": float(a["type_ratio"])}
    if a.get("radius") is not None:
        partial["radius"] = float(a["radius"])
    if a.get("url"):
        try:
            theme = I.infer_url(str(a["url"]), name=a.get("name"), overrides=partial)
        except FetchError as e:
            raise ToolError(f"Could not read {a['url']}: {e}. Pass colors and fonts instead.")
    else:
        if not partial:
            raise ToolError("Give a url, or hints: colors, heading_font, body_font.")
        theme = T.complete(partial, name=a.get("name") or "Custom theme")
    theme.pop("evidence", None)
    text = T.summary(theme)
    notes = (theme.get("source") or {}).get("notes") or []
    if notes:
        text += "\nNotes: " + "; ".join(notes[:4])
    text += "\nShow the user this theme and ask what to change before building slides with it."
    return text, theme


def t_match_font(a):
    F, _, _, _ = _deck()
    w = int(a.get("weight") or 400)
    r = F.match_stack(str(a.get("font") or ""), weights=(w,))
    google, system = F.catalog()
    key = r["source"].lower() if r.get("source") else ""
    known = system.get(key) or google.get(key)
    alts = r.get("alternatives") or []
    if not alts and known and "w" in known:
        alts = [x for x in F.nearest(known, known["cat"], (w,), top=4) if x["family"] != r["family"]][:3]
    how = {"available": "Google Slides has it", "metric-compatible": "metric-compatible stand-in, same line breaks",
           "equivalent": "look-alike", "nearest": "nearest by measurement", "generic": "default for the generic family",
           "default": "unknown font; default for its category"}.get(r["how"], r["how"])
    text = f"{r.get('source') or a.get('font')} → {r['family']} ({how}, score {r['score']})"
    if alts:
        text += "\nAlternatives: " + ", ".join(f"{x['family']} ({x['score']})" for x in alts)
    return text, {"family": r["family"], "how": r["how"], "score": r["score"], "source": r.get("source"), "alternatives": alts}


def deck_icon(name, color, icon_set="lucide"):
    """An icon for a deck: 'set:name', a name in the theme's icon set, or the best search hit there."""
    name = str(name or "").strip().lower()
    if not name:
        return None
    try:
        if ":" in name:
            p, n = _icon_id(name)
            return icons.svg_text(_row(p, n), color)
        try:
            return icons.svg_text(icons._icon(icon_set, name.replace(" ", "-")), color)
        except Exception:
            pass
        res = icons._search(name, icon_set, "", "", "", "", "", 0, 1, False)["items"]
        if not res:
            res = icons._search(name, "", "", "icon", "", "", "", 0, 1, False)["items"]
        if res:
            return icons.svg_text(icons._icon(res[0]["set"], res[0]["name"]), color)
    except Exception:  # noqa: BLE001 - a missing icon shouldn't sink the deck
        return None
    return None


MAX_IMAGE = 8_000_000


def deck_image(src):
    """Image bytes from a public https URL or a data: URI (PNG, JPEG, GIF, WebP); None if unavailable."""
    F, I, T, FetchError = _deck()
    from deck import web
    src = str(src or "").strip()
    try:
        if src.startswith("data:"):
            head, _, data = src.partition(",")
            raw = base64.b64decode(data) if ";base64" in head else urllib.parse.unquote_to_bytes(data)
        elif src.startswith(("https://", "http://")):
            _, _, raw = web.fetch(src, accept="image/*", max_bytes=MAX_IMAGE)
        else:
            return None
        from PIL import Image
        import io as _io
        im = Image.open(_io.BytesIO(raw))
        im.verify()
        if im.format not in ("PNG", "JPEG", "GIF", "WEBP"):
            return None
        if im.format in ("GIF", "WEBP"):
            im = Image.open(_io.BytesIO(raw))
            buf = _io.BytesIO()
            im.convert("RGBA").save(buf, "PNG")
            raw = buf.getvalue()
        return raw if len(raw) <= MAX_IMAGE else None
    except Exception:  # noqa: BLE001
        return None


def _theme_for(a, T):
    theme = a.get("theme")
    if isinstance(theme, dict) and theme.get("colors"):
        theme = T.complete({k: theme[k] for k in ("colors", "fonts", "type", "radius", "icons", "logo", "name") if k in theme},
                           name=theme.get("name") or "Theme")
        if isinstance(a["theme"].get("logo"), dict):
            theme["logo"] = a["theme"]["logo"]
    else:
        hints = {k: a.get(k) for k in ("url", "colors", "heading_font", "body_font", "type_ratio", "radius", "name") if a.get(k)}
        if not hints:
            hints = {"colors": {"accent1": T.DEFAULT_ACCENT}}
        _, theme = t_infer_theme(hints)
    return _type_and_grid(a, T, theme)


def _grid_arg(a):
    g = a.get("grid")
    if g is None or isinstance(g, bool):
        return {}
    if not isinstance(g, dict):
        raise ToolError("grid is true, false or {columns, rows, show}.")
    out = {}
    for k, lo, hi in (("columns", 1, 24), ("rows", 1, 12)):
        if g.get(k) is not None:
            if not isinstance(g[k], (int, float)) or not lo <= g[k] <= hi:
                raise ToolError(f"grid.{k} is a whole number from {lo} to {hi}.")
            out[k] = int(g[k])
    return out


def _type_and_grid(a, T, theme):
    """type_system (canon | modular) and grid columns/rows: recompute the type sizes and the grid from them."""
    system = a.get("type_system")
    if system not in (None, "canon", "modular"):
        raise ToolError("type_system is canon (Vignelli: body, 2× headings, few sizes) or modular (a ratio scale).")
    cr = _grid_arg(a)
    if not system and not cr:
        return theme
    ty = dict(theme.get("type") or {})
    if system:
        ty["system"] = system
        ty.pop("sizes", None)
    keep = {k: theme[k] for k in ("colors", "fonts", "radius", "icons", "name") if k in theme}
    logo = theme.get("logo")
    theme = T.complete({**keep, "type": ty, "grid": {k: v for k, v in (theme.get("grid") or {}).items() if k in ("columns", "rows")} | cr},
                       name=theme.get("name") or "Theme")
    if logo:
        theme["logo"] = logo
    return theme


SKILL_PARTS = {"skill": "SKILL.md", "reference": "REFERENCE.md", "schema": "deck.schema.json"}
ADAPTER_NOTE = (
    "How build_deck renders the deck object: role cover and section use those layouts; a table component → table; "
    "a chart with exhibit_type bar/column/dot and data [{label, value}] → bar chart (other chart types → table, reported); "
    "1-4 metric components with data {value, label} → big numbers; a diagram with exhibit_type process/sequence/workflow and "
    "data [{title, text}] or entities in order → process; a comparison diagram with data {columns: [{title, points, highlight}]} → "
    "comparison; other diagrams → indented outline (reported); image/ui with asset_ref (https or data: URL) → text beside picture; "
    "text components carry display text in content (lines starting '- ' become bullets, also on opening and key_line slides, under the headline; 'Title: text' items become cards); "
    "a callout → aside or chart takeaway; decision/close slides with one or two texts → closing slide. Sources come from "
    "source_ids and the evidence of quantitative components; limitations go in a footnote. Anything else is listed as a "
    "deviation, never dropped silently.")


def t_get_presentation_skill(a):
    from deck import canonical as K
    part = a.get("part") or "skill"
    if part not in (*SKILL_PARTS, "all"):
        raise ToolError("part must be skill, reference, schema or all.")
    parts = list(SKILL_PARTS) if part == "all" else [part]
    text = "\n\n".join(f"===== {SKILL_PARTS[p]} =====\n{K.skill_text(p)}" for p in parts)
    if part in ("skill", "all"):
        text += "\n\n===== Renderer: svgslid.es build_deck =====\n" + ADAPTER_NOTE + (
            " Flow: infer_theme (show the user) → reason with this skill → check_deck with the deck object → repair → "
            "build_deck with deck and theme → report the validation it returns. list_layouts gives the layout library "
            "(executive summary, key question, exhibit with key-results panel, options matrix, heatmap, table with bars, "
            "segment matrix, small multiples, SCR, dilemma, feature trio, results focus, next steps, people) for slides passed directly.")
        from deck import unslop as U
        text += "\n\n===== Unslop =====\n" + U.prompt()
    return text, {"part": part, "files": [SKILL_PARTS[p] for p in parts]}


def _unslop_lines(report):
    from deck import unslop as U
    return U.lines(report.get("unslop") or [])


def _canonical(a):
    from deck import canonical as K
    doc = a.get("deck")
    if not isinstance(doc, dict):
        raise ToolError("deck must be the deck object from the presentation-reasoning skill (deck.schema.json).")
    return K, doc, K.check(doc)


def t_check_deck(a):
    """Gates a machine can check, then a dry run of the layout: no file."""
    F, I, T, FetchError = _deck()
    from deck.build import build
    K, doc, res = _canonical(a)
    out = {"status": res["status"], "gates": res["gates"], "headlines": res["headlines"]}
    lines = [f"Status: {res['status']}."]
    if res["schema_errors"] or res["reference_errors"]:
        g12 = next(g for g in res["gates"] if g["id"].startswith("G12"))
        lines.append("G12 Output fails; fix these before anything else:\n- " + "\n- ".join(g12["findings"][:20]))
        return "\n".join(lines), out
    spec, dev, mapping = K.adapt(doc)
    theme = _theme_for(a, T)
    stub = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
    _, report = build(spec, theme, icon=None, image=lambda src: stub)
    v = K.gate_report(doc, res, report, dev, rendered=False)
    out["status"] = v["status"]
    lines[0] = f"Status: {v['status']}."
    out.update(validation=v, deviations=dev,
               slides=[{**m, **({"variant": r["variant"]} if r.get("variant") else {}), "warnings": r["warnings"]}
                       for m, r in zip(mapping, report["slides"])])
    fails = [g for g in v["gates"] if g["status"] == "fail"]
    if fails:
        lines.append("Failing gates:\n" + "\n".join(f"- {g['id']}: " + "; ".join(g["findings"][:4]) for g in fails))
    if report["warnings"]:
        lines.append("Won't fit as written (G11):\n- " + "\n- ".join(report["warnings"]))
    if dev:
        lines.append("Shown differently by this renderer:\n- " + "\n- ".join(f"{d['slide']}/{d['component']}: {d['deviation']}" for d in dev))
    out["unslop"] = report.get("unslop", [])
    if out["unslop"]:
        lines.append("Reads as machine-made (unslop; fix in the deck object):\n- " + "\n- ".join(_unslop_lines(report)))
    lines.append("Headline-only test (read these in order; they must argue the answer alone):\n" +
                 "\n".join(f"{i + 1}. {h['headline']}" for i, h in enumerate(res["headlines"])))
    lines.append("Gates marked not_verified need your judgment (contract, pyramid logic, coverage, exhibit semantics).")
    return "\n\n".join(lines), out


def t_build_deck(a):
    F, I, T, FetchError = _deck()
    from deck.build import build
    from drive import upload_and_share
    K = doc = res = None
    dev, mapping = [], []
    if a.get("deck") is not None:
        K, doc, res = _canonical(a)
        if res["schema_errors"] or res["reference_errors"]:
            g12 = next(g for g in res["gates"] if g["id"].startswith("G12"))
            raise ToolError("The deck object fails G12 Output; nothing was built. Fix:\n- " + "\n- ".join(g12["findings"][:20]))
        spec, dev, mapping = K.adapt(doc)
        a = {**a, "title": a.get("title") or (doc.get("contract") or {}).get("subject")}
    else:
        spec = {"slides": a.get("slides") or []}
    if not isinstance(spec["slides"], list) or not spec["slides"]:
        raise ToolError("Give slides, or deck (the presentation-reasoning deck object).")
    if a.get("grid"):
        spec["grid"] = a["grid"]
    theme = _theme_for(a, T)
    icon_set = (theme.get("icons") or {}).get("set") or "lucide"
    try:
        pptx, report = build(spec, theme, icon=lambda n, c: deck_icon(n, c, icon_set), image=deck_image)
    except ValueError as e:
        raise ToolError(str(e))
    title = re.sub(r"[^A-Za-z0-9 ._-]+", "", (a.get("title") or "Deck").strip())[:80].strip(" .") or "Deck"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / f"{title}.pptx"
        out.write_bytes(pptx)
        link = upload_and_share(out)
    lines = [f"Made a {len(report['slides'])}-slide deck: {link}",
             "It opens in Google Slides with the theme, layouts and fonts set; every shape and text box is editable. "
             "The link works for 7 days. To keep it, open it and choose File > Make a copy.",
             "Slides: " + "; ".join(f"{r['n']} {r['layout']}" + (f" ({r['variant']})" if r.get("variant") else "") for r in report["slides"])]
    if report["warnings"]:
        lines.append("Fix before sharing (edit the copy and build again):\n- " + "\n- ".join(report["warnings"]))
    if report.get("notes"):
        lines.append("Could be tighter:\n- " + "\n- ".join(report["notes"]))
    if report.get("unslop"):
        lines.append("Reads as machine-made (unslop):\n- " + "\n- ".join(_unslop_lines(report)))
    if report.get("info"):
        lines.append("Theme and grid:\n- " + "\n- ".join(report["info"]))
    data = {"link": link, "fonts": report.get("fonts"), "unslop": report.get("unslop", []), "retention_days": 7, "title_size": report["title_size"], "slides": report["slides"],
            "warnings": report["warnings"], "notes": report.get("notes", []), "theme": {k: theme[k] for k in ("name", "colors", "fonts") if k in theme}}
    if doc is not None:
        v = K.gate_report(doc, res, report, dev, rendered=True)
        data.update(validation=v, deviations=dev, slides=[{**m, **r} for m, r in zip(mapping, report["slides"])])
        lines.append(f"Validation: {v['status']}; render_status {v['render_status']} (Slides hasn't been read back).")
        if dev:
            lines.append("Shown differently by this renderer:\n- " + "\n- ".join(v["deviations"]))
        fails = [g for g in v["gates"] if g["status"] == "fail"]
        if fails:
            lines.append("Failing gates:\n" + "\n".join(f"- {g['id']}: " + "; ".join(g["findings"][:3]) for g in fails))
        by = {}
        for g in v["gates"]:
            by.setdefault(g["status"], []).append(g["id"].split()[0])
        lines.append("Gates: " + "; ".join(f"{k} {', '.join(by[k])}" for k in ("pass", "fail", "not_verified", "not_applicable") if by.get(k)) + ".")
    return "\n".join(lines), data


def t_list_layouts(a):
    _deck()
    from deck import library as LIB
    fam, built_only = a.get("family"), bool(a.get("built_only"))
    if fam not in (None, "core", "consulting", "pitch"):
        raise ToolError("family is core, consulting or pitch.")
    rows = [c for c in LIB.CORE + LIB.CATALOG
            if (fam is None or c["family"] in (fam, "both")) and (not built_only or c["status"] == "built")]
    built = [c for c in rows if c["status"] == "built"]
    planned = [c for c in rows if c["status"] != "built"]
    lines = [f"{len(built)} layouts build_deck can use (set layout, or give the fields and it's inferred):"]
    lines += [f"- {c['id']} ({c['family']}): {c['use']}" + (f" Fields: {', '.join(f'{k} {v}' for k, v in c['fields'].items())}." if c.get("fields") else "")
              for c in built]
    if planned:
        lines.append("Planned, not built yet (compose them from the built layouts for now):")
        lines += [f"- {c['id']}: {c['use']}" for c in planned]
    lines.append("Every library layout sits on the theme's grid; add \"grid\": true to a slide (or to build_deck) to see the guides, "
                 "and \"tracker\" to label the section in the top-right margin.")
    return "\n".join(lines), {"layouts": rows}


def t_make_grid(a):
    _deck()
    from deck import grid as G
    from deck import theme as T
    show = a.get("show") or ["margins", "columns", "rows"]
    bad = [x for x in show if x not in ("margins", "columns", "rows", "baseline", "units")]
    if bad:
        raise ToolError(f"show takes margins, columns, rows, baseline and units, not {', '.join(map(str, bad))}.")
    cr = _grid_arg({"grid": {k: a.get(k) for k in ("columns", "rows")}})
    if a.get("theme"):
        th = _type_and_grid({"grid": cr, "type_system": a.get("type_system")}, T, _theme_for({"theme": a["theme"]}, T))
        g = G.Grid.for_theme(th)
        sizes = th["type"]["sizes"]
    else:
        body = a.get("body", 18)
        if not isinstance(body, (int, float)) or not 8 <= body <= 48:
            raise ToolError("body is the body text size in points, 8 to 48.")
        w, h = a.get("width", 720), a.get("height", 405)
        if not all(isinstance(v, (int, float)) and 100 <= v <= 3000 for v in (w, h)):
            raise ToolError("width and height are the slide size in points, 100 to 3000 (Google Slides 16:9 is 720 × 405).")
        g = G.Grid.make(w, h, body=body, columns=cr.get("columns", 12), rows=cr.get("rows", 4),
                        gutter_lines=a.get("gutter_lines", 1), interval_lines=a.get("interval_lines", 1), margin_lines=a.get("margin_lines", 1.5))
        sizes = G.canon_sizes(body)
    svg = g.svg(tuple(show))
    url = copy_link([], [svg], None, None, g.width)
    table = G.type_table(g, sizes)
    findings = g.check()
    d = g.to_dict()
    lines = [f"Grid: {g.name}. Type area {d['type_area'][2]:g} × {d['type_area'][3]:g} pt at {d['type_area'][0]:g}, {d['type_area'][1]:g}; "
             f"columns {d['column_width']:g} pt with {g.gutter:g} pt gutters; fields {g.row_h:g} pt tall, {g.interval:g} pt apart.",
             f"Paste it on a slide: open {url} in a desktop browser, click Copy for Slides, click the slide and press Cmd+V (Ctrl+V). "
             "It arrives as one group of thin guides the size of the slide; move it to the top-left corner if it lands elsewhere, and lock or delete it like any shape. For a whole deck, build_deck with grid: true writes the grid as native Slides guides instead.",
             "Type on this grid (size / leading in pt): " + "; ".join(f"{k} {v['size']:g}/{v['leading']:g}" for k, v in table.items()),
             "Splits evenly into " + ", ".join(f"{n} parts of {g.columns // n}" for n in g.nests() if 1 < n < g.columns) + f" columns, or {g.columns} single columns."]
    if findings:
        lines.append("Against Brockmann and Vignelli: " + " ".join(findings))
    return "\n".join(lines), {"grid": d, "type": table, "findings": findings, "svg": svg, "copy_for_slides_link": url}


def t_unslop(a):
    _deck()
    from deck import unslop as U
    if a.get("slides") or a.get("deck") is not None:
        F, I, T, FetchError = _deck()
        from deck.build import build
        if a.get("deck") is not None:
            K, doc, res = _canonical(a)
            if res["schema_errors"] or res["reference_errors"]:
                raise ToolError("The deck object fails G12 Output; run check_deck first.")
            spec, _, _ = K.adapt(doc)
        else:
            spec = {"slides": a["slides"]}
        stub = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
        _, report = build(spec, _theme_for(a, T), icon=None, image=lambda src: stub)
        found = report.get("unslop", [])
    elif a.get("text") or a.get("titles"):
        as_list = lambda v: [v] if isinstance(v, str) else [x for x in (v or []) if isinstance(x, str)]  # noqa: E731
        found = U.merge(U.check_text(as_list(a.get("text")), as_list(a.get("titles"))))
    else:
        cat = U.summary()
        text = U.prompt() + f"\n\nSources ({len(cat['sources'])}): " + "; ".join(f"{x['title']} ({x['added']})" for x in cat["sources"])
        return text, cat
    if not found:
        return "No tells found.", {"findings": []}
    return "Reads as machine-made:\n- " + "\n- ".join(U.lines(found)), {"findings": found}


TOOLS = {"search_icons": t_search_icons, "get_icon": t_get_icon, "list_icon_sets": t_list_icon_sets,
         "copy_for_slides_link": t_copy_for_slides_link, "make_slides_file": t_make_slides_file, "search_help": t_search_help,
         "infer_theme": t_infer_theme, "match_font": t_match_font, "build_deck": t_build_deck,
         "check_deck": t_check_deck, "get_presentation_skill": t_get_presentation_skill,
         "list_layouts": t_list_layouts, "make_grid": t_make_grid, "unslop": t_unslop}


# ---------------------------------------------------------------- JSON-RPC

def _err(mid, code, msg):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": msg}}


async def _handle(msg):
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return _err(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid Request")
    mid, method, params = msg.get("id"), msg["method"], msg.get("params") or {}
    if "id" not in msg:  # notification (initialized, cancelled, ...): nothing to say
        return None
    server, tools = catalog()
    if method == "initialize":
        want = params.get("protocolVersion")
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": want if want in PROTOCOLS else PROTOCOLS[0],
            "capabilities": {"tools": {"listChanged": False}, "resources": {"listChanged": False}, "prompts": {"listChanged": False},
                             "extensions": {"io.modelcontextprotocol/ui": {"mimeTypes": [UI_MIME]}}},
            "serverInfo": {"name": server["name"], "title": server["title"], "version": VERSION, "websiteUrl": SITE + "/mcp"},
            "instructions": server["instructions"] + " " + server.get("instructions_remote", "")}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": tools}}
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        fn = TOOLS.get(name)
        if not fn or not any(t["name"] == name for t in tools):
            return _err(mid, -32602, f"Unknown tool: {name}")
        if not isinstance(args, dict):
            return _err(mid, -32602, "arguments must be an object")
        try:
            out = await run_in_threadpool(fn, args)
            text, data = out[0], out[1]
            result = {"content": [{"type": "text", "text": text}], "structuredContent": data, "isError": False}
            if len(out) > 2:
                result["_meta"] = out[2]
        except ToolError as e:
            result = {"content": [{"type": "text", "text": str(e)}], "isError": True}
        except (TypeError, ValueError) as e:
            result = {"content": [{"type": "text", "text": f"Bad arguments: {e}"}], "isError": True}
        except Exception as e:  # noqa: BLE001 - report, don't 500
            result = {"content": [{"type": "text", "text": f"Server error: {type(e).__name__}"}], "isError": True}
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"resources": [ui_resource()[0]] + [r for r, _ in skill_resources().values()]}}
    if method == "resources/templates/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"resourceTemplates": []}}
    if method == "resources/read":
        entry, content = ui_resource()
        uri = params.get("uri")
        if uri in skill_resources():
            return {"jsonrpc": "2.0", "id": mid, "result": {"contents": [skill_resources()[uri][1]]}}
        if uri != entry["uri"]:
            return _err(mid, -32002, f"Resource not found: {uri}")
        return {"jsonrpc": "2.0", "id": mid, "result": {"contents": [content]}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"prompts": [PROMPT]}}
    if method == "prompts/get":
        if params.get("name") != PROMPT["name"]:
            return _err(mid, -32602, f"Unknown prompt: {params.get('name')}")
        return {"jsonrpc": "2.0", "id": mid, "result": prompt_messages(params.get("arguments") or {})}
    return _err(mid, -32601, f"Method not found: {method}")


@router.post("/mcp")
async def mcp_post(request: Request):
    try:
        body = json.loads(await request.body() or b"null")
    except ValueError:
        return JSONResponse(_err(None, -32700, "Parse error"), status_code=400)
    if isinstance(body, list):
        out = [r for r in [await _handle(m) for m in body] if r is not None]
        return JSONResponse(out) if out else Response(status_code=202)
    r = await _handle(body)
    return JSONResponse(r) if r is not None else Response(status_code=202)


@router.delete("/mcp", include_in_schema=False)
def mcp_delete():
    return Response(status_code=405, headers={"Allow": "POST"})


@router.get("/mcp", include_in_schema=False)
def mcp_get(request: Request):
    accept = request.headers.get("accept", "")
    if "text/event-stream" in accept and "text/html" not in accept:
        return Response(status_code=405, headers={"Allow": "POST"})
    if "text/markdown" in accept:
        return icons.md_response(mcp_markdown(), "/mcp")
    return mcp_page()


@router.get("/mcp.md", include_in_schema=False)
def mcp_md():
    return icons.md_response(mcp_markdown(), "/mcp")


CLIENTS = [
    ("Claude", "add a custom connector (Customize > Connectors > Add custom connector) and paste the URL. On Team and Enterprise plans, an Owner adds it for the organization."),
    ("ChatGPT", "turn on developer mode (Settings > Apps > Advanced settings), then create an app with the URL."),
    ("Claude Code", "claude mcp add --transport http svg-to-slides https://svgslid.es/mcp"),
    ("Cursor, VS Code and others", 'add a server with type "http" and url https://svgslid.es/mcp to the MCP settings.'),
]
LOCAL = '{"mcpServers": {"svg-to-slides": {"command": "npx", "args": ["-y", "svgslides-mcp"]}}}'


def _first(desc):
    """The first sentence of a tool description, for people rather than models."""
    m = re.match(r"(.+?\.)(\s|$)", desc)
    return m.group(1) if m else desc


def mcp_markdown():
    _server, tools = catalog()
    out = ["# SVG to Slides MCP server", "",
           "> Connect an AI agent to svgslid.es: search about 550,000 open-license icons and put icons or any SVG into "
           "Google Slides as native, editable shapes.", "",
           f"- Remote server (Streamable HTTP, no sign-in): {SITE}/mcp",
           f"- Local server (adds copy straight to your clipboard and local files): `npx -y svgslides-mcp`", "",
           "## Connect"] + [f"- {n}: {how}" for n, how in CLIENTS] + [
           f"- Local, in any client's JSON config: `{LOCAL}`", "", "## Tools"]
    out += [f"- `{t['name']}`: {_first(t['description'])}" for t in tools]
    out += ["- `copy_for_slides` (local server only): puts the shapes on your clipboard, ready for Cmd+V in Google Slides.",
            "- `svg_to_slides_payload` (local server only): the raw Google Slides clipboard payload, for developers.", "",
            "## How shapes reach your slide",
            "Google Slides can't import SVG files, and its API can only draw preset shapes. SVG to Slides writes the "
            "shapes in Slides' own clipboard format; you click a slide and press Cmd+V (Ctrl+V on Windows). "
            "The remote server hands you a Copy for Slides link for that; the local server puts them on your clipboard directly.", ""]
    return "\n".join(out)


def mcp_page():
    _server, tools = catalog()
    esc = html.escape
    rows = "".join(f"<li><code>{esc(t['name'])}</code> {esc(_first(t['description']))}</li>" for t in tools)
    clients = "".join(f"<li><b>{esc(n)}</b>: {esc(how) if not how.startswith('claude mcp') else '<code>' + esc(how) + '</code>'}</li>" for n, how in CLIENTS)
    main = (f'<div class="wrap mcp"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; MCP server</p>'
            '<h1>SVG to Slides MCP server</h1>'
            '<p class="lede">Connect an AI agent to svgslid.es. It can search about 550,000 open-license icons and put icons or any SVG '
            'into Google Slides as native, editable shapes.</p>'
            f'<h2>Remote server</h2><p>No sign-in. Streamable HTTP at</p><p><code class="big">{SITE}/mcp</code></p><ul>{clients}</ul>'
            '<h2>Local server</h2><p>Runs on your computer with Node.js. It adds <code>copy_for_slides</code>, which puts the shapes '
            'straight on your clipboard, and reads SVG files from your disk.</p>'
            f'<pre><code>{esc(LOCAL)}</code></pre>'
            f'<h2>Tools</h2><ul class="tools">{rows}'
            '<li><code>copy_for_slides</code> Local server only. Puts icons or SVGs on your clipboard as Google Slides shapes.</li>'
            '<li><code>svg_to_slides_payload</code> Local server only. The raw Slides clipboard payload, for developers.</li></ul>'
            '<h2>How shapes reach your slide</h2><p>Google Slides can&rsquo;t import SVG files, and its API can only draw preset shapes. '
            'SVG to Slides writes the shapes in Slides&rsquo; own clipboard format, and you paste them: click a slide and press '
            'Cmd+V (Ctrl+V on Windows). The remote server hands you a Copy for Slides link for that step; the local server puts the '
            'shapes on your clipboard itself. Nothing is sent to Google, and no Google permission is involved.</p></div>')
    style = ("<style>.mcp h2{margin:36px 0 10px;font-size:28px}.mcp ul{padding-left:20px}.mcp li{margin:6px 0}"
             ".mcp code.big{font-size:18px;background:var(--tint);padding:6px 10px;border-radius:6px}"
             ".mcp pre{background:#f6f7f8;padding:12px;border-radius:8px;overflow:auto;font-size:13px}</style>")
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "SVG to Slides MCP server",
          "applicationCategory": "DeveloperApplication", "operatingSystem": "Any", "url": SITE + "/mcp",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
          "description": "MCP server for icons and editable SVG shapes in Google Slides."}
    return icons.page("SVG to Slides MCP Server: Icons and SVGs in Google Slides for AI Agents",
                      "Connect Claude, ChatGPT or Cursor to svgslid.es: search about 550,000 free icons and put icons or SVGs into "
                      "Google Slides as editable shapes.", "/mcp", style + main, jsonld=[ld], md="/mcp.md")


# ---------------------------------------------------------------- discovery

@router.get("/.well-known/mcp/server-card.json", include_in_schema=False)
def server_card():
    server, tools = catalog()
    return JSONResponse({
        "$schema": "https://static.modelcontextprotocol.io/schemas/2025-09-29/server.schema.json",
        "name": "es.svgslid/svg-to-slides", "title": server["title"], "version": VERSION,
        "description": "Icons and editable SVG shapes for Google Slides: search about 550,000 open-license icons, copy icons or SVGs into Slides, make Slides files.",
        "websiteUrl": SITE + "/mcp",
        "remotes": [{"type": "streamable-http", "url": SITE + "/mcp"}],
        "packages": [{"registryType": "npm", "identifier": "svgslides-mcp", "version": VERSION, "transport": {"type": "stdio"}}],
        "tools": [{"name": t["name"], "title": t.get("title"), "description": t["description"]} for t in tools],
    }, headers={"Cache-Control": "public, max-age=3600"})


@router.get("/.well-known/ard.json", include_in_schema=False)
def ard():
    return JSONResponse({
        "specVersion": "0.91",
        "entries": [{
            "identifier": "urn:air:svgslid.es:mcp:svg-to-slides",
            "displayName": "SVG to Slides",
            "type": "application/mcp-server-card+json",
            "url": SITE + "/.well-known/mcp/server-card.json",
            "description": "Search about 550,000 open-license icons and put icons or any SVG into Google Slides as editable shapes.",
            "representativeQueries": [
                "Find a free rocket icon for my Google Slides deck",
                "Put this SVG logo into Google Slides as editable shapes",
                "Copy six outline icons onto a slide as a grid",
                "Turn these SVG files into a Google Slides file",
            ],
            "capabilities": [t["name"] for t in catalog()[1]],
        }],
    }, headers={"Cache-Control": "public, max-age=3600"})


# ---------------------------------------------------------------- /copy page

@router.get("/copy", include_in_schema=False)
def copy_page():
    main = ('<div class="wrap cpwrap"><p class="crumb"><a href="/">SVG to Slides</a> &rsaquo; <a href="/icons">Icons</a> &rsaquo; Copy for Slides</p>'
            '<h1 id="cp-title">Copy for Google Slides</h1>'
            '<p class="lede" id="cp-lede">Getting the shapes ready&hellip;</p>'
            '<div id="cp" class="cp" aria-live="polite"></div>'
            '<noscript><p>This page needs JavaScript to copy shapes for Google Slides.</p></noscript>'
            '<p class="how">Copy for Slides puts the shapes on your clipboard in Google Slides&rsquo; own format. Click your slide and press '
            'Cmd+V (Ctrl+V on Windows). They arrive as native shapes you can recolor, resize and edit. Nothing is uploaded: '
            'SVGs in this link stay in your browser. <a href="/mcp">About the MCP server</a>.</p></div>'
            '<script src="/static/icons/copy.js" defer></script>')
    return icons.page("Copy for Google Slides | SVG to Slides",
                      "Copy icons and SVGs into Google Slides as editable shapes.", "/copy", main, robots="noindex,follow")
