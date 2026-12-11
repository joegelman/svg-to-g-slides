"""Infer a slide theme from a website.

    theme = infer_url("https://example.com")            # → deck.theme.complete(...) result
    theme = infer_html(html, base_url, fetch=...)       # same, from markup you already have

Reads the page's stylesheets, computes the styles of the elements that carry a brand (body, the
first headings, body copy, links, the main button, header and footer), weights colors by the job
they do on the page, maps the fonts to Google Fonts (deck.fonts), turns heading sizes into a slide
type scale, and records where each value came from in theme["sources"].
"""
import math
import re
import urllib.parse
from collections import defaultdict

import lxml.html

from . import color as C
from . import fonts as F
from . import theme as T
from .css import Sheet, Styler
from .web import FetchError, fetch, text_of

MAX_SHEETS = 16
MAX_CSS = 6_000_000
BRAND_VAR = re.compile(r"(^|-)(brand|primary|accent|secondary|highlight|cta|theme|main|key)(-|$)", re.I)
COLOR_PROPS = ("color", "background-color", "background", "border-color", "fill", "stroke", "outline-color", "text-decoration-color")
BUTTON_SEL = ("button, input[type=submit], [role=button], a[class*=btn], a[class*=button], a[class*=Button], a[class*=cta], "
              "[class*=btn-primary], [class*=button-primary]")
ICON_HINTS = [("lucide", "lucide"), ("ph-", "ph"), ("phosphor", "ph"), ("material-symbols", "material-symbols"),
              ("material-icons", "material-symbols"), ("ti-", "tabler"), ("tabler", "tabler"), ("bi-", "bi"),
              ("heroicon", "heroicons"), ("fa-", "fa6-solid"), ("remixicon", "ri"), ("ri-", "ri")]


def infer_url(url, name=None, overrides=None, allow_private=False):
    final, ctype, data = fetch(url, accept="text/html,application/xhtml+xml", allow_private=allow_private)
    if "html" not in ctype and b"<html" not in data[:2000].lower():
        raise FetchError(f"{url} is not an HTML page")
    return infer_html(text_of(data, ctype), final, name=name, overrides=overrides,
                      fetch_fn=lambda u, accept="*/*", max_bytes=3_000_000: fetch(u, accept=accept, max_bytes=max_bytes, allow_private=allow_private))


def infer_html(html, base_url, name=None, overrides=None, fetch_fn=None):
    doc = lxml.html.fromstring(html.encode("utf-8") if isinstance(html, str) else html)
    sheet = Sheet()
    notes = []
    _load_styles(doc, base_url, sheet, fetch_fn, notes)
    st = Styler(doc, sheet)
    ev = _evidence(doc, st, sheet)
    partial = _partial(ev, doc, sheet, base_url, fetch_fn, notes)
    partial["name"] = name or _site_name(doc, base_url)
    partial["source"] = {"kind": "url", "url": base_url, "stylesheets": ev["n_sheets"], "rules": len(sheet.rules), "notes": notes}
    if overrides:
        partial = _merge(partial, overrides)
    return T.complete(partial)


# ---------------------------------------------------------------- loading

def _load_styles(doc, base, sheet, fetch_fn, notes):
    hrefs = []
    for link in doc.iter("link"):
        rel = (link.get("rel") or "").lower()
        if "stylesheet" in rel and link.get("href") and "print" not in (link.get("media") or "").lower():
            hrefs.append(urllib.parse.urljoin(base, link.get("href")))
    total = 0
    for el in doc.iter("style"):
        sheet.add(el.text or "", base)
    seen = set()
    queue = [(h, 0) for h in hrefs]
    loaded = 0
    while queue and loaded < MAX_SHEETS and fetch_fn:
        href, depth = queue.pop(0)
        if href in seen or "fonts.googleapis.com" in href and depth > 0:
            continue
        seen.add(href)
        try:
            final, ctype, data = fetch_fn(href, accept="text/css,*/*;q=0.1")
        except FetchError as e:
            notes.append(f"stylesheet skipped: {e}")
            continue
        total += len(data)
        if total > MAX_CSS:
            notes.append("stylesheet budget reached")
            break
        n_before = len(sheet.imports)
        sheet.add(text_of(data, ctype), final)
        loaded += 1
        for b, u in sheet.imports[n_before:]:
            if depth < 1:
                queue.append((urllib.parse.urljoin(b or final, u), depth + 1))
    sheet.n_sheets = loaded + len(list(doc.iter("style")))


# ---------------------------------------------------------------- evidence

def _first(doc, xpath, pred=None):
    for el in doc.xpath(xpath):
        if pred is None or pred(el):
            return el
    return None


def _either(*els):
    return next((e for e in els if e is not None), None)


def _text_len(el):
    return len(" ".join(el.itertext()).strip())


def _visible(el):
    # Skip what's plainly hidden; computing layout is out of scope.
    while el is not None and isinstance(el.tag, str):
        if el.get("hidden") is not None or el.get("aria-hidden") == "true" or "display:none" in (el.get("style") or "").replace(" ", ""):
            return False
        if el.tag in ("template", "noscript", "dialog"):
            return False
        el = el.getparent()
    return True


def _css(el, sel):
    from cssselect import HTMLTranslator
    try:
        return el.xpath(HTMLTranslator().css_to_xpath(sel))
    except Exception:  # noqa: BLE001
        return []


def _evidence(doc, st, sheet):
    body = _either(_first(doc, "//body"), doc)
    main = _either(_first(doc, "//main"), _first(doc, "//*[@role='main']"), body)
    shown = lambda e: _visible(e) and _text_len(e) > 1  # noqa: E731
    h1 = _first(doc, "//h1", shown)
    h2 = _either(_first(main, ".//h2", shown), _first(doc, "//h2", _visible))
    h3 = _either(_first(main, ".//h3", shown), _first(doc, "//h3", _visible))
    p = _either(_first(main, ".//p", lambda e: _visible(e) and _text_len(e) > 60), _first(doc, "//p", lambda e: _visible(e) and _text_len(e) > 20),
                _first(doc, "//p"))
    link = _either(_first(main, ".//p//a | .//li//a", shown), _first(doc, "//main//a", _visible))
    header = _either(_first(doc, "//header"), _first(doc, "//nav"))
    footer = _first(doc, "//footer")
    buttons = [b for b in _css(doc, BUTTON_SEL) if _visible(b) and _text_len(b) > 1][:24]
    # Links styled as buttons (utility-class CTAs): any link with a background of its own.
    for a in list(main.iter("a"))[:80]:
        if a not in buttons and _visible(a) and _text_len(a) > 1 and st.computed(a).get("background-color"):
            buttons.append(a)

    ev = {"n_sheets": getattr(sheet, "n_sheets", 0), "weights": defaultdict(float), "why": defaultdict(list)}

    def vote(raw, w, why, el=None):
        if not raw:
            return
        p_ = C.parse(raw, current=(st.computed(el).get("color") if el is not None else None))
        if not p_ or p_[1] < 0.35:
            return
        hexc = C.over(p_[0], p_[1], ev.get("bg_hex") or "#FFFFFF")
        ev["weights"][hexc] += w
        if why not in ev["why"][hexc]:
            ev["why"][hexc].append(why)

    bcs = st.computed(body)
    bg = st.background(body) or st.background(doc.getroottree().getroot())
    bgp = C.parse(bg) if bg else None
    ev["bg_hex"] = bgp[0] if bgp and bgp[1] > 0.5 else "#FFFFFF"
    ev["bg_why"] = "page background" if bgp else "default (no page background set)"
    tp = C.parse(bcs.get("color"))
    ev["text_hex"] = C.over(tp[0], tp[1], ev["bg_hex"]) if tp else None

    ev["body_font"] = (p is not None and st.computed(p)) or bcs
    ev["h"] = [(tag, el, st.computed(el)) for tag, el in (("h1", h1), ("h2", h2), ("h3", h3)) if el is not None]
    ev["p"] = st.computed(p) if p is not None else bcs

    for tag, el, cs in ev["h"]:
        vote(cs.get("color"), {"h1": 3, "h2": 2, "h3": 1}[tag], f"{tag} color", el)
    if link is not None:
        vote(st.computed(link).get("color"), 4, "link color", link)
    best_btn = None
    for i, b in enumerate(buttons):
        cs = st.computed(b)
        bgc = cs.get("background-color")
        pb = C.parse(st.background(b)) if bgc else None
        if pb and pb[1] > 0.5 and not C.is_neutral(pb[0]):
            vote(bgc, 6 if best_btn is None else 2, "button background", b)
            if best_btn is None:
                best_btn = b
        elif i < 6:
            vote(cs.get("color"), 1, "button text", b)
    ev["button"] = st.computed(best_btn) if best_btn is not None else (st.computed(buttons[0]) if buttons else None)
    for el, why in ((header, "header background"), (footer, "footer background")):
        if el is not None:
            vote(st.computed(el).get("background-color"), 2, why, el)

    # Brand-named custom properties anywhere on :root / html / body
    root_vars = {}
    for el in (doc.getroottree().getroot(), body):
        for k, v in st.computed(el).items():
            if k.startswith("--"):
                root_vars[k] = v
    for k, v in root_vars.items():
        if BRAND_VAR.search(k[2:]) and not re.search(r"(foreground|-fg|text|border|ring|muted|radius|font|shadow|size|width)", k, re.I):
            from .css import resolve_vars
            val = resolve_vars(v, root_vars)
            if val and re.fullmatch(r"\s*[\d.]+\s+[\d.]+%\s+[\d.]+%\s*", val):  # shadcn: "222 47% 11%"
                val = f"hsl({val})"
            vote(val, 5 if re.search(r"brand|primary", k, re.I) else 3, f"CSS variable {k}")

    # How often each color is declared anywhere (weak signal)
    counts = defaultdict(int)
    for r in sheet.rules:
        for name, value, _ in r.decls:
            if name in COLOR_PROPS:
                for m in re.findall(r"#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?|oklch|oklab|hwb)\([^)]*\)", value):
                    counts[m] += 1
    for raw, n in sorted(counts.items(), key=lambda kv: -kv[1])[:40]:
        vote(raw, min(2.0, math.log2(n + 1) / 2), f"used {n}× in CSS")
    return ev


# ---------------------------------------------------------------- evidence → partial theme

def _cluster(weights):
    """Merge near-identical colors; the heavier one names the group."""
    out = []
    for hexc, w in sorted(weights.items(), key=lambda kv: -kv[1]):
        for g in out:
            if C.distance(hexc, g[0]) < 0.06:
                g[1] += w
                g[2].append(hexc)
                break
        else:
            out.append([hexc, w, [hexc]])
    return out


def _partial(ev, doc, sheet, base, fetch_fn, notes):
    bg, text = ev["bg_hex"], ev["text_hex"]
    cols, src = {"background": bg}, {"colors.background": ev["bg_why"]}
    if text:
        cols["text"] = text
        src["colors.text"] = "body text color"
    groups = _cluster(ev["weights"])
    why = ev["why"]
    # Accents: chromatic, used for real (weight), and neither near-black nor near-white nor the text color.
    # Dark brand colors (navy headings) suit text2 better than an accent; they're accents only when
    # the brand has nothing brighter.
    def accent_ok(g, lo):
        return (not C.is_neutral(g[0]) and g[1] >= 1.0 and lo <= C.oklch(g[0])[0] <= 0.93
                and C.distance(g[0], bg) > 0.1 and (not text or C.distance(g[0], text) > 0.1))
    chroma = [g for g in groups if accent_ok(g, 0.42)] or [g for g in groups if accent_ok(g, 0.25)]
    neutrals = [g for g in groups if C.is_neutral(g[0])]
    picked = []
    for g in chroma:
        # Shades of a color already picked (a hover blue next to the brand blue) aren't new accents.
        if len(picked) < 6 and all(C.distance(g[0], q[0]) >= 0.12 for q in picked):
            picked.append(g)
    for i, g in enumerate(picked):
        cols[f"accent{i + 1}"] = g[0]
        src[f"colors.accent{i + 1}"] = "; ".join(why[g[0]][:3])
    # A deep brand color for text2: a dark heading color or the darkest strong brand color
    dark_bg = C.luminance(bg) < 0.18
    deep = [g for g in groups if (C.oklch(g[0])[0] < 0.45) != dark_bg and g[1] >= 2 and C.distance(g[0], text or bg) > 0.05
            and not C.is_neutral(g[0], 0.02) and all(C.distance(g[0], q[0]) > 0.1 for q in picked)]
    if deep:
        cols["text2"] = deep[0][0]
        src["colors.text2"] = "; ".join(why[deep[0][0]][:2])
    # A second surface: a light (or, on dark sites, dark) tint used as a background
    surfaces = [g for g in groups if any("background" in w for w in why[g[0]]) and g[0] != bg
                and (C.oklch(g[0])[0] > 0.9) != dark_bg and C.distance(g[0], bg) < 0.25]
    if surfaces:
        cols["background2"] = surfaces[0][0]
        src["colors.background2"] = "; ".join(why[surfaces[0][0]][:2])
    if not chroma and neutrals:
        notes.append("no brand color found; accents derived")

    fonts, fsrc = {}, {}
    faces = _face_index(sheet)
    metrics_for = (lambda n: _face_metrics(faces, n, fetch_fn)) if fetch_fn else None
    if ev["h"]:
        tag, el, cs = ev["h"][0]
        w = int(cs.get("font-weight") or 700)
        m = F.match_stack(cs.get("font-family"), weights=(w,), metrics_for=metrics_for)
        m["weight"] = w
        fonts["heading"] = m
        fsrc["fonts.heading"] = f"{tag} font-family"
    p = ev["p"]
    wb = int(p.get("font-weight") or 400)
    mb = F.match_stack(p.get("font-family"), weights=(wb,), metrics_for=metrics_for)
    mb["weight"] = wb
    fonts["body"] = mb
    fsrc["fonts.body"] = "body copy font-family"
    if "heading" not in fonts:
        fonts["heading"] = dict(mb, weight=700)

    # Type: heading sizes → ratio; tracking and case from h1
    sizes = [cs["font-size"] for _, _, cs in ev["h"]]
    body_px = p.get("font-size") or 16.0
    ratios = []
    seq = sizes + [body_px]
    for a, b in zip(seq, seq[1:]):
        if a and b and a > b:
            ratios.append(a / b)
    if sizes and body_px and sizes[0] > body_px:
        steps = len(sizes)
        ratios.append((sizes[0] / body_px) ** (1 / max(steps, 1)))
    web_ratio = math.exp(sum(map(math.log, ratios)) / len(ratios)) if ratios else 1.25
    # Web hero type runs larger than slides need; keep the brand's contrast, compressed to a slide range.
    ratio = round(min(max(1 + (web_ratio - 1) * 0.6, 1.15), 1.333), 3)
    ty = {"ratio": ratio, "web_ratio": round(web_ratio, 3)}
    if ev["h"]:
        cs = ev["h"][0][2]
        ty["tracking"] = {"heading": cs.get("_ls", 0.0), "body": p.get("_ls", 0.0)}
        ty["line_height"] = {"heading": min(max(cs.get("_lh", 1.1), 0.9), 1.4), "body": min(max(p.get("_lh", 1.35), 1.1), 1.8)}
        if str(cs.get("text-transform", "")).lower() == "uppercase":
            ty["heading_case"] = "upper"
    radius = 8
    btn = ev.get("button")
    if btn and btn.get("border-radius"):
        from .css import length
        raw = str(btn["border-radius"]).strip()
        r = raw if "(" in raw else raw.split()[0]
        px = length(r, btn.get("font-size") or 16, 16, pct_of=40)
        if r.endswith("%") and px is not None:
            radius = "pill" if float(r[:-1]) >= 30 else round(px * 0.6, 1)
        elif px is not None:
            radius = "pill" if px >= 40 else round(min(px * 0.6, 24), 1)
        src["radius"] = "main button corners"
    out = {"colors": cols, "fonts": fonts, "type": ty, "radius": radius, "sources": {**src, **fsrc},
           "evidence": {"sizes_px": {"h": [round(s, 1) for s in sizes], "body": round(body_px, 1)},
                        "candidates": [{"color": g[0], "weight": round(g[1], 2), "why": why[g[0]][:4]} for g in groups[:12]]}}
    out["icons"] = _icons(doc)
    out["logo"] = _logo(doc, base)
    return out


def _face_index(sheet):
    idx = defaultdict(list)
    for f in sheet.font_faces:
        idx[f["family"].lower()].append(f)
    return idx


def _face_metrics(faces, name, fetch_fn, cache={}):  # noqa: B006 - per-process cache on purpose
    """Metrics from the site's own font file for `name`, when it serves one."""
    key = name.lower()
    if key in cache:
        return cache[key]
    cache[key] = None
    for face in faces.get(key, [])[:2]:
        for base, u in face["src"]:
            if u.startswith("data:"):
                continue
            url = urllib.parse.urljoin(base or "", u)
            try:
                _, _, data = fetch_fn(url, accept="font/woff2,font/woff,*/*;q=0.1", max_bytes=2_500_000)
                cache[key] = F.metrics_from_file(data)
                return cache[key]
            except Exception:  # noqa: BLE001 - any failure: no metrics
                continue
    return None


def _icons(doc):
    blob = " ".join((el.get("class") or "") for el in doc.iter() if isinstance(el.tag, str) and el.get("class"))[:200000].lower()
    for hint, prefix in ICON_HINTS:
        if hint in blob:
            return {"set": prefix, "style": "outline", "detected": hint}
    return {"set": "lucide", "style": "outline"}


SVG_CASE = {n.lower(): n for n in (
    "viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform", "patternUnits", "patternContentUnits",
    "patternTransform", "clipPathUnits", "maskUnits", "maskContentUnits", "markerWidth", "markerHeight", "refX", "refY",
    "spreadMethod", "startOffset", "textLength", "lengthAdjust", "stdDeviation", "baseProfile",
    "linearGradient", "radialGradient", "clipPath", "textPath", "foreignObject", "feGaussianBlur", "feOffset", "feBlend",
    "feColorMatrix", "feComposite", "feFlood", "feMerge", "feMergeNode", "feMorphology", "feDropShadow")}


def _svg_markup(el):
    svg = lxml.html.tostring(el, encoding="unicode")
    svg = re.sub(r"(?<=[\s<])(" + "|".join(SVG_CASE) + r")(?=[\s=>/])", lambda m: SVG_CASE[m.group(1)], svg)
    svg = re.sub(r"</(" + "|".join(SVG_CASE) + r")>", lambda m: "</" + SVG_CASE[m.group(1)] + ">", svg)
    if "xmlns=" not in svg:
        svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    return svg


def _logo(doc, base):
    def is_logo(el):
        hay = " ".join(el.get(a) or "" for a in ("class", "id", "alt", "aria-label", "src", "title")).lower()
        return "logo" in hay or "brand" in hay
    scope = _either(_first(doc, "//header"), _first(doc, "//nav"), doc)
    for el in scope.iter("svg", "img"):
        if is_logo(el) or (el.getparent() is not None and is_logo(el.getparent())):
            if el.tag == "img" and el.get("src"):
                return {"url": urllib.parse.urljoin(base, el.get("src")), "where": "header image"}
            if el.tag == "svg":
                return {"svg": _svg_markup(el), "where": "inline SVG in the header"}
    home = _first(scope, ".//a[@href='/' or @href='./' or @href='#']")
    if home is not None:
        for el in home.iter("svg", "img"):
            if el.tag == "img" and el.get("src"):
                return {"url": urllib.parse.urljoin(base, el.get("src")), "where": "home link image"}
            if el.tag == "svg":
                return {"svg": _svg_markup(el), "where": "inline SVG in the home link"}
    for link in doc.iter("link"):
        if "icon" in (link.get("rel") or "") and (link.get("type") == "image/svg+xml" or (link.get("href") or "").endswith(".svg")):
            return {"url": urllib.parse.urljoin(base, link.get("href")), "where": "SVG favicon"}
    return None


def _site_name(doc, base):
    for xp in ("//meta[@property='og:site_name']/@content", "//meta[@name='application-name']/@content"):
        v = doc.xpath(xp)
        if v and v[0].strip():
            return v[0].strip()
    t = doc.xpath("//title/text()")
    if t and t[0].strip():
        return re.split(r"\s+[|·–—-]\s+", t[0].strip())[-1][:60]
    return urllib.parse.urlsplit(base).hostname or "Website theme"


def _merge(a, b):
    out = dict(a)
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out
