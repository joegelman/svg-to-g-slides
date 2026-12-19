"""Just enough of a CSS engine to read a brand off a page: stylesheet parsing (tinycss2), selector
matching (cssselect over lxml), the cascade with specificity and !important, inheritance, custom
properties with var() fallbacks, and lengths in px (rem, em, %, pt, vw, clamp, calc, min, max) at a
1440 px desktop viewport.

Only the properties a theme needs are computed: color, background-color, font-family, font-size,
font-weight, line-height, letter-spacing, text-transform, border-radius."""
import math
import re

import tinycss2
from cssselect import HTMLTranslator, SelectorError, parse as parse_selector

VIEWPORT_W, VIEWPORT_H = 1440, 900
INHERITED = {"color", "font-family", "font-size", "font-weight", "line-height", "letter-spacing", "text-transform", "font-style"}
WANTED = INHERITED | {"background-color", "border-radius"}
SKIP_PSEUDO = re.compile(r"::?(before|after|placeholder|selection|marker|first-letter|first-line|backdrop|file-selector-button|"
                         r"-webkit-[\w-]+|-moz-[\w-]+|hover|focus|focus-visible|focus-within|active|visited|target|checked|"
                         r"disabled|invalid|indeterminate|autofill|placeholder-shown|open|popover-open|modal)\b", re.I)
_translator = HTMLTranslator()


# ---------------------------------------------------------------- parsing

class Rule:
    __slots__ = ("selector", "spec", "decls", "order", "xpath", "key")

    def __init__(self, selector, spec, decls, order, key):
        self.selector, self.spec, self.decls, self.order, self.key, self.xpath = selector, spec, decls, order, key, None


def _decls(content):
    out = []
    for d in tinycss2.parse_declaration_list(content, skip_comments=True, skip_whitespace=True):
        if d.type == "declaration":
            out.append((d.lower_name if not d.name.startswith("--") else d.name, tinycss2.serialize(d.value).strip(), d.important))
    return out


def _media_ok(prelude):
    q = tinycss2.serialize(prelude).lower()
    if "prefers-color-scheme" in q and "dark" in q:
        return False
    if re.search(r"(^|[\s,])print\b", q) and "screen" not in q and "all" not in q:
        return False
    for kind, num, unit in re.findall(r"(min|max)-width\s*:\s*([\d.]+)\s*(px|em|rem)?", q):
        px = float(num) * (16 if unit in ("em", "rem") else 1)
        if kind == "min" and px > VIEWPORT_W:
            return False
        if kind == "max" and px < VIEWPORT_W:
            return False
    for kind, num, unit in re.findall(r"width\s*(>=|<=|>|<)\s*([\d.]+)\s*(px|em|rem)?", q):
        px = float(num) * (16 if unit in ("em", "rem") else 1)
        if (kind in (">=", ">") and px > VIEWPORT_W) or (kind in ("<=", "<") and px < VIEWPORT_W):
            return False
    return True


def _key(sel):
    """Tag, classes and id the rightmost compound selector requires, for quick rejection."""
    last = re.split(r"\s*[>+~]\s*|\s+(?![^(]*\))", sel.strip())[-1]
    last = re.sub(r"\([^)]*\)", "", last)
    tag = re.match(r"^([a-zA-Z][\w-]*)", last)
    classes = {_unescape(c) for c in re.findall(r"\.((?:\\.|[\w-])+)", last)}
    ids = re.findall(r"#((?:\\.|[\w-])+)", last)
    return (tag.group(1).lower() if tag else None, frozenset(classes), _unescape(ids[0]) if ids else None)


def _unescape(s):
    s = re.sub(r"\\([0-9a-fA-F]{1,6})\s?", lambda m: chr(int(m.group(1), 16)), s)
    return re.sub(r"\\(.)", r"\1", s)


class Sheet:
    def __init__(self):
        self.rules = []
        self.font_faces = []   # {family, src: [url...], weight}
        self.imports = []      # url strings
        self.n = 0

    def add(self, css_text, base_url=None):
        self._walk(tinycss2.parse_stylesheet(css_text, skip_comments=True, skip_whitespace=True), base_url)

    def _walk(self, rules, base):
        for r in rules:
            if r.type == "qualified-rule":
                self._qualified(r.prelude, r.content)
            elif r.type == "at-rule":
                kw = r.lower_at_keyword
                if kw == "media" and r.content is not None and not _media_ok(r.prelude):
                    continue
                if kw in ("media", "supports", "layer", "container", "scope", "document", "-moz-document") and r.content is not None:
                    self._walk(tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True), base)
                elif kw == "font-face" and r.content is not None:
                    d = {k: v for k, v, _ in _decls(r.content)}
                    urls = re.findall(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", d.get("src", ""))
                    if d.get("font-family"):
                        self.font_faces.append({"family": d["font-family"].strip("'\" "), "src": [(base, u) for u in urls],
                                                "weight": d.get("font-weight", "400")})
                elif kw == "import":
                    m = re.search(r"url\(\s*['\"]?([^'\")]+)|['\"]([^'\"]+)['\"]", tinycss2.serialize(r.prelude))
                    if m:
                        self.imports.append((base, m.group(1) or m.group(2)))

    def _qualified(self, prelude, content):
        decls = [d for d in _decls(content) if d[0] in WANTED or d[0].startswith("--") or d[0] in ("background", "font")]
        if not decls:
            return
        self.n += 1
        for sel in _split(tinycss2.serialize(prelude)):
            sel = sel.strip()
            if not sel or SKIP_PSEUDO.search(sel):
                continue
            sel = re.sub(r":root\b", "html", sel)
            try:
                spec = parse_selector(sel)[0].specificity()
            except (SelectorError, Exception):  # noqa: BLE001 - unsupported selector: skip it
                continue
            self.rules.append(Rule(sel, spec, decls, self.n, _key(sel)))


def _split(selector_list):
    out, depth, cur = [], 0, ""
    for ch in selector_list:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


# ---------------------------------------------------------------- cascade

class Styler:
    """Computes the wanted properties for elements of one parsed HTML document."""

    def __init__(self, doc, sheet):
        self.doc, self.sheet = doc, sheet
        self._cache = {}
        self._matched = {}

    def _relevant_rules(self, el):
        tag = el.tag.lower() if isinstance(el.tag, str) else ""
        classes = set((el.get("class") or "").split())
        eid = el.get("id")
        for r in self.sheet.rules:
            t, cl, i = r.key
            if t and t != "*" and t != tag:
                continue
            if cl and not cl <= classes:
                continue
            if i and i != eid:
                continue
            yield r

    def _matches(self, rule, el):
        if rule.xpath is None:
            try:
                rule.xpath = _translator.css_to_xpath(rule.selector)
            except Exception:  # noqa: BLE001
                rule.xpath = False
        if rule.xpath is False:
            return False
        hit = self._matched.get(rule.selector)
        if hit is None:
            try:
                hit = set(self.doc.xpath(rule.xpath))
            except Exception:  # noqa: BLE001
                hit = set()
            self._matched[rule.selector] = hit
        return el in hit

    def declared(self, el):
        """name → value after the cascade, for this element alone (no inheritance)."""
        found = []
        for r in self._relevant_rules(el):
            if self._matches(r, el):
                for name, value, imp in r.decls:
                    found.append(((imp, 0) + tuple(r.spec) + (r.order,), name, value))
        inline = el.get("style")
        if inline:
            for name, value, imp in _decls(inline):
                found.append(((imp, 1, 0, 0, 0, 10 ** 9), name, value))
        found.sort(key=lambda x: x[0])
        out = {}
        for _, name, value in found:
            if name == "background":
                c = _bg_color(value)
                if c:
                    out["background-color"] = c
            elif name == "font":
                out.update(_font_shorthand(value))
            else:
                out[name] = value
        return out

    def computed(self, el):
        if el in self._cache:
            return self._cache[el]
        parent = el.getparent()
        pc = self.computed(parent) if parent is not None and isinstance(parent.tag, str) else _initial()
        own = self.declared(el)
        cs = {k: v for k, v in pc.items() if k in INHERITED or k.startswith("--")}
        cs.setdefault("background-color", None)
        cs["background-color"] = None
        cs["border-radius"] = None
        # custom properties first (they inherit), then everything else with var() resolved
        for k, v in own.items():
            if k.startswith("--"):
                cs[k] = v
        for k, v in own.items():
            if k.startswith("--"):
                continue
            v = resolve_vars(v, cs)
            if v is None or v.strip().lower() in ("inherit", "unset") and k in INHERITED:
                continue
            if v.strip().lower() in ("initial", "revert", "revert-layer"):
                cs[k] = _initial().get(k)
                continue
            if k == "font-size":
                cs[k] = length(v, pc["font-size"], root=self.root_size(), pct_of=pc["font-size"]) or pc["font-size"]
            elif k == "font-weight":
                cs[k] = _weight(v, pc["font-weight"])
            elif k == "line-height":
                cs[k] = v
            else:
                cs[k] = v
        # line-height and letter-spacing as numbers relative to this font size
        cs["_lh"] = _line_height(cs.get("line-height"), cs["font-size"], self.root_size())
        cs["_ls"] = _letter_spacing(cs.get("letter-spacing"), cs["font-size"], self.root_size())
        self._cache[el] = cs
        return cs

    _root = None

    def root_size(self):
        if self._root is None:
            self._root = 16.0
            html = self.doc.getroottree().getroot()
            own = self.declared(html)
            if own.get("font-size"):
                v = resolve_vars(own["font-size"], {k: v for k, v in own.items() if k.startswith("--")})
                self._root = length(v, 16, root=16, pct_of=16) or 16.0
        return self._root

    def background(self, el):
        """The background color that shows behind el: its own, else the nearest ancestor's."""
        while el is not None and isinstance(el.tag, str):
            bg = self.computed(el).get("background-color")
            if bg and bg.strip().lower() not in ("transparent", "none", "initial", "inherit", "unset"):
                return bg
            el = el.getparent()
        return None


def _initial():
    return {"color": "#000000", "font-family": "serif", "font-size": 16.0, "font-weight": 400, "line-height": "normal",
            "letter-spacing": "normal", "text-transform": "none", "background-color": None, "border-radius": None}


def _bg_color(v):
    v = v.strip()
    if re.search(r"gradient\(", v):
        m = re.search(r"(#[0-9a-fA-F]{3,8}|(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb|color)\([^)]*\)|var\([^)]*\))", v)
        return m.group(1) if m else None
    parts = re.findall(r"(?:[\w-]+\([^()]*(?:\([^()]*\)[^()]*)*\)|#[0-9a-fA-F]+|[\w-]+)", v)
    for p in reversed(parts):
        if p.startswith(("#", "rgb", "hsl", "oklch", "oklab", "lab", "lch", "hwb", "color(", "var(")) or p.lower() in _NAMED_OK:
            return p
    return None


_NAMED_OK = {"white", "black", "transparent"}


def _font_shorthand(v):
    m = re.match(r"^(?P<pre>.*?)(?P<size>[\d.]+(?:px|rem|em|pt|%)|var\([^)]*\))(?:\s*/\s*(?P<lh>[\w.%()-]+))?\s+(?P<fam>.+)$", v.strip())
    if not m:
        return {}
    out = {"font-size": m.group("size"), "font-family": m.group("fam")}
    if m.group("lh"):
        out["line-height"] = m.group("lh")
    w = re.search(r"\b([1-9]00|bold|bolder|lighter)\b", m.group("pre") or "")
    if w:
        out["font-weight"] = w.group(1)
    return out


def resolve_vars(value, props, depth=0):
    if value is None or "var(" not in value or depth > 12:
        return value
    out, i = "", 0
    while True:
        j = value.find("var(", i)
        if j < 0:
            return out + value[i:]
        out += value[i:j]
        k, depth_p = j + 4, 1
        while k < len(value) and depth_p:
            depth_p += value[k] == "("
            depth_p -= value[k] == ")"
            k += 1
        inner = value[j + 4:k - 1]
        name, _, fallback = inner.partition(",")
        v = props.get(name.strip())
        if v is None:
            v = fallback.strip() if fallback else None
        if v is None:
            return None
        out += resolve_vars(v, props, depth + 1) or ""
        i = k


_KEYWORD_SIZES = {"xx-small": 9, "x-small": 10, "small": 13, "medium": 16, "large": 18, "x-large": 24, "xx-large": 32, "xxx-large": 48}


def length(v, em=16.0, root=16.0, pct_of=None):
    """A CSS length → px, or None."""
    v = str(v or "").strip().lower()
    if not v:
        return None
    if v in _KEYWORD_SIZES:
        return float(_KEYWORD_SIZES[v])
    if v == "larger":
        return em * 1.2
    if v == "smaller":
        return em / 1.2
    expr = v
    def unit(m):
        n, u = float(m.group(1)), m.group(2) or ""
        return str({"px": n, "": n, "rem": n * root, "em": n * em, "%": n / 100 * (pct_of if pct_of is not None else em),
                    "pt": n * 4 / 3, "vw": n / 100 * VIEWPORT_W, "vh": n / 100 * VIEWPORT_H, "vmin": n / 100 * VIEWPORT_H,
                    "vmax": n / 100 * VIEWPORT_W, "svw": n / 100 * VIEWPORT_W, "dvw": n / 100 * VIEWPORT_W, "lvw": n / 100 * VIEWPORT_W,
                    "cqw": n / 100 * 1200, "cqi": n / 100 * 1200, "ch": n * em * 0.5, "ex": n * em * 0.5, "lh": n * em * 1.2,
                    "q": n * 0.25 * 96 / 25.4, "mm": n * 96 / 25.4, "cm": n * 96 / 2.54, "in": n * 96}.get(u, n))
    expr = re.sub(r"(-?\d*\.?\d+(?:e[-+]?\d+)?)(px|rem|em|%|pt|vw|vh|vmin|vmax|svw|dvw|lvw|cqw|cqi|ch|ex|lh|q|mm|cm|in)?(?![\w])", unit, expr)
    expr = expr.replace("calc(", "(")
    bare = re.sub(r"\b(clamp|min|max)\(", "(", expr)
    # Only numbers, + - * /, parentheses and commas reach eval; no powers, no names.
    if len(expr) > 300 or "**" in bare or not re.fullmatch(r"[\d.eE+\-*/(),\s]*", bare):
        return None
    try:
        val = eval(expr, {"__builtins__": {}}, {"clamp": lambda a, b, c: max(a, min(b, c)), "min": min, "max": max})  # noqa: S307 - digits, operators and three functions only
        return float(val)
    except Exception:  # noqa: BLE001
        return None


def _weight(v, parent):
    v = str(v).strip().lower()
    if v in ("normal", "regular"):
        return 400
    if v == "bold":
        return 700
    if v == "bolder":
        return min(900, parent + 300) if parent < 600 else 900
    if v == "lighter":
        return max(100, parent - 300)
    try:
        return int(float(v))
    except ValueError:
        return parent


def _line_height(v, size, root):
    v = str(v or "normal").strip().lower()
    if v in ("normal", "", "none"):
        return 1.2
    try:
        return float(v)
    except ValueError:
        px = length(v, size, root, pct_of=size)
        return round(px / size, 3) if px and size else 1.2


def _letter_spacing(v, size, root):
    v = str(v or "normal").strip().lower()
    if v in ("normal", "", "0"):
        return 0.0
    px = length(v, size, root)
    return round(px / size, 4) if px is not None and size else 0.0
