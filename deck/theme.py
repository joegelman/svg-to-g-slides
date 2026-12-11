"""The theme every deck is built from, and the rules that fill one in.

A theme can come from a deck or template (detected), a website (deck.infer), or a few hints from
a description (Claude supplies them as a partial theme). complete() fills every gap by rule and
records where each value came from, so the preview can say "found on the site" or "derived".

    {
      "name": "...",
      "colors": {"text", "background", "text2", "background2", "accent1".."accent6", "link"},   # "#RRGGBB"
      "sources": {"colors.accent1": "button background", ...},
      "fonts": {"heading": {"family", "weight", "how", "score", "source", "alternatives"}, "body": {...}},
      "type": {"ratio", "sizes": {"display", "title", "heading", "subheading", "body", "small", "caption"},
               "min", "line_height": {"heading", "body"}, "tracking": {"heading", "body"}, "heading_case"},
      "grid": {"width": 720, "height": 405, "margin", "columns", "gutter", "baseline"},
      "radius": pt | "pill",
      "icons": {"set", "style"},
      "logo": {"url" | "svg", "where"} | null,
      "dark": bool
    }

Colors map onto a Google Slides / PowerPoint theme: text → dk1, background → lt1, text2 → dk2,
background2 → lt2, accent1–6, link → hlink (to_scheme).
"""
import copy

from . import color as C
from . import fonts as F

SLIDE_W, SLIDE_H = 720, 405
ROLES = ["text", "background", "text2", "background2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "link"]
DEFAULT_ACCENT = "#1A73E8"
# Hue offsets for accents a brand doesn't supply: complement first, then the triad and neighbors.
DERIVED_HUES = [180, 60, -60, 120, -120]


def _set(theme, path, value, why):
    node = theme
    keys = path.split(".")
    for k in keys[:-1]:
        node = node.setdefault(k, {})
    node[keys[-1]] = value
    theme.setdefault("sources", {})[path] = why


def _font(spec, default_family, default_weight):
    """A font spec (a name, a stack, or a dict from fonts.match) → a resolved dict."""
    if isinstance(spec, dict) and spec.get("family") and spec.get("how"):
        out = dict(spec)
    else:
        name = spec.get("family") if isinstance(spec, dict) else spec
        if not name:
            out = {"family": default_family, "how": "default", "score": 0.5, "source": None, "alternatives": []}
        else:
            out = F.match_stack(name, weights=(default_weight,))
        if isinstance(spec, dict) and spec.get("weight"):
            out["weight"] = spec["weight"]
    out.setdefault("weight", default_weight)
    out["weight"] = _available_weight(out["family"], out["weight"])
    return out


def _available_weight(family, want):
    google, _ = F.catalog()
    g = google.get(family.lower())
    if not g or not g.get("weights"):
        return 700 if want >= 600 and family in F.SLIDES_BUILTIN else (400 if family in F.SLIDES_BUILTIN else want)
    return min(g["weights"], key=lambda w: (abs(w - want), -w))


def type_scale(ratio=1.25, body=18, minimum=11):
    r = max(1.1, min(float(ratio or 1.25), 1.6))
    def rnd(x):
        return max(minimum, round(x))
    return {"display": min(rnd(body * r ** 5), 72), "title": rnd(body * r ** 3), "heading": rnd(body * r ** 2),
            "subheading": rnd(body * r), "body": rnd(body), "small": rnd(body / r), "caption": rnd(body / r / r)}


def _distinct(c, others, limit=0.08):
    return all(C.distance(c, o) >= limit for o in others)


def complete(partial=None, name=None):
    """Fill every gap in a partial theme by rule. Never changes a value that's already there, except
    text colors that fail contrast (fixed, and noted in sources)."""
    t = copy.deepcopy(partial or {})
    t.setdefault("sources", {})
    if name:
        t["name"] = name
    t.setdefault("name", "Untitled theme")
    cols = t.setdefault("colors", {})
    # Any CSS color in, "#RRGGBB" out; translucent colors as they show on the background.
    bg_in = C.parse(cols.get("background")) if cols.get("background") else None
    for role in list(cols):
        p = C.parse(cols[role])
        if p is None:
            cols.pop(role)
        else:
            cols[role] = C.over(p[0], p[1], bg_in[0] if bg_in and role != "background" else "#FFFFFF")

    # Background and text
    if not cols.get("background"):
        _set(t, "colors.background", "#FFFFFF", "default")
    bg = cols["background"]
    t["dark"] = C.luminance(bg) < 0.18
    if not cols.get("text"):
        _set(t, "colors.text", "#F5F5F4" if t["dark"] else "#1C1E22", "default")
    elif C.contrast(cols["text"], bg) < 4.5:
        _set(t, "colors.text", C.readable_on(bg), f"fixed for contrast (was {cols['text']})")

    # Accents: keep the brand's, derive the rest around accent1
    found = [cols[f"accent{i}"] for i in range(1, 7) if cols.get(f"accent{i}")]
    if not found:
        _set(t, "colors.accent1", DEFAULT_ACCENT, "default")
        found = [DEFAULT_ACCENT]
    L, Cc, H = C.oklch(found[0])
    L = min(max(L, 0.5), 0.72)
    Cc = min(max(Cc, 0.1), 0.18)
    accents = [(c, None) for c in found]
    for off in DERIVED_HUES:
        if len(accents) >= 6:
            break
        cand = C.from_oklch(L, Cc, (H + off) % 360)
        if _distinct(cand, [a for a, _ in accents]):
            accents.append((cand, off))
    have = {cols.get(f"accent{j}") for j in range(1, 7)}
    spare = [(c, off) for c, off in accents if c not in have]
    for i in range(1, 7):
        if not cols.get(f"accent{i}") and spare:
            c, off = spare.pop(0)
            _set(t, f"colors.accent{i}", c, f"derived from accent1 (hue {off:+d}°)" if off is not None else "brand color")

    # Second text and background colors: a deep and a pale version of the brand color
    a1 = cols["accent1"]
    _, c1, h1 = C.oklch(a1)
    if not cols.get("text2"):
        _set(t, "colors.text2", C.from_oklch(0.88 if t["dark"] else 0.32, min(c1, 0.09), h1), "derived from accent1 (" + ("light" if t["dark"] else "deep") + ")")
    if not cols.get("background2"):
        _set(t, "colors.background2", C.from_oklch(0.27 if t["dark"] else 0.965, min(c1, 0.015), h1), "derived from accent1 (" + ("dark surface" if t["dark"] else "pale") + ")")
    if not cols.get("link"):
        link = a1 if C.contrast(a1, bg) >= 3 else cols["text2"]
        _set(t, "colors.link", link, "accent1" if link == a1 else "text2 (accent1 too light for links)")

    # Fonts
    fonts = t.setdefault("fonts", {})
    fonts["heading"] = _font(fonts.get("heading"), "Inter", 700)
    if fonts.get("body"):
        fonts["body"] = _font(fonts["body"], "Inter", 400)
    else:
        # One brand font: the body uses the heading family at a reading weight.
        h = fonts["heading"]
        fonts["body"] = {**h, "weight": _available_weight(h["family"], 400), "alternatives": []}
        t["sources"]["fonts.body"] = "same family as the heading font"
    fonts["body"]["weight"] = _available_weight(fonts["body"]["family"], fonts["body"].get("weight") or 400)

    # Type
    ty = t.setdefault("type", {})
    ty.setdefault("ratio", 1.25)
    ty.setdefault("min", 11)
    ty.setdefault("system", "modular")
    if ty["system"] == "canon":
        # Vignelli: few sizes, headings twice the body, subheads at body size in bold.
        from .grid import canon_sizes
        base = canon_sizes(ty.get("body", 18), minimum=ty["min"])
    else:
        base = type_scale(ty["ratio"], ty.get("body", 18), ty["min"])
    ty["sizes"] = {**base, **(ty.get("sizes") or {})}
    ty.setdefault("line_height", {})
    ty["line_height"].setdefault("heading", 1.1)
    ty["line_height"].setdefault("body", 1.35)
    ty.setdefault("tracking", {})
    ty["tracking"].setdefault("heading", 0.0)
    ty["tracking"].setdefault("body", 0.0)
    ty.setdefault("heading_case", "none")

    # Grid (deck/grid.py): one line of body text sets the gutters and field intervals; margins are
    # 1.5 lines; every leading and field height sits on the baseline unit.
    if "grid" not in t or "line" not in t["grid"]:
        from .grid import Grid
        g0 = t.get("grid") or {}
        G = Grid.make(g0.get("width", SLIDE_W), g0.get("height", SLIDE_H), body=ty["sizes"]["body"],
                      columns=g0.get("columns", 12), rows=g0.get("rows", 4),
                      gutter_lines=g0.get("gutter_lines", 1.0), interval_lines=g0.get("interval_lines", 1.0),
                      margin_lines=g0.get("margin_lines", 1.5), body_ratio=min(1.5, max(1.15, ty["line_height"]["body"])))
        t["grid"] = {**g0, "width": G.width, "height": G.height, "margin": G.margin["left"], "margins": G.margin,
                     "columns": G.columns, "rows": G.rows, "gutter": G.gutter, "interval": G.interval,
                     "baseline": G.unit, "line": G.line, "row_height": G.row_h}
    t.setdefault("radius", 8)
    t.setdefault("icons", {"set": "lucide", "style": "outline"})
    t.setdefault("logo", None)
    return t


def to_scheme(theme):
    """Theme colors as a Slides / PowerPoint color scheme (dk1, lt1, dk2, lt2, accent1–6, hlink, folHlink)."""
    c = theme["colors"]
    return {"dk1": c["text"], "lt1": c["background"], "dk2": c["text2"], "lt2": c["background2"],
            **{f"accent{i}": c[f"accent{i}"] for i in range(1, 7)}, "hlink": c["link"], "folHlink": c["accent5"]}


def summary(theme):
    """A few lines for a chat reply."""
    c, f, ty = theme["colors"], theme["fonts"], theme["type"]
    src = theme.get("sources", {})
    def why(k):
        s = src.get(f"colors.{k}")
        return f" ({s})" if s else ""
    lines = [f"Theme: {theme['name']}" + (" (dark)" if theme.get("dark") else "")]
    lines.append("Colors: " + ", ".join(f"{k} {c[k]}{why(k)}" for k in ROLES))
    for role in ("heading", "body"):
        x = f[role]
        how = {"available": "same font", "metric-compatible": "metric-compatible stand-in", "equivalent": "look-alike",
               "nearest": f"nearest by metrics, score {x.get('score')}", "generic": "generic default", "default": "default"}.get(x.get("how"), x.get("how"))
        alt = f"; also {', '.join(a['family'] for a in x.get('alternatives') or [])}" if x.get("alternatives") else ""
        lines.append(f"{role.title()} font: {x['family']} {x['weight']}" + (f" for {x['source']}" if x.get("source") and x["source"].lower() != x["family"].lower() else "") + f" ({how}{alt})")
    s = ty["sizes"]
    lines.append(f"Type scale {ty['ratio']}: display {s['display']}, title {s['title']}, heading {s['heading']}, body {s['body']}, caption {s['caption']} pt"
                 + (", headings in capitals" if ty.get("heading_case") == "upper" else ""))
    lines.append(f"Corners: {theme['radius'] if theme['radius'] == 'pill' else str(theme['radius']) + ' pt'}. Icons: {theme['icons']['set']} {theme['icons']['style']}."
                 + (f" Logo: {theme['logo'].get('url') or 'inline SVG'}." if theme.get("logo") else ""))
    return "\n".join(lines)
