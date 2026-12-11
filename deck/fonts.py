"""Match any font a brand uses to a font Google Slides has.

Slides offers every Google Fonts family plus a few web-safe fonts. A font from a website or a
brand guide is matched down this ladder, first hit wins:

  1. available   the same family, after cleaning the name ("__Inter_d65c78", "InterVariable",
                 "Inter Display" → Inter)
  2. equivalent  a known stand-in, metric-compatible first (Arial → Arimo keeps line breaks)
  3. nearest     closest by measurement: x-height, cap height and average width per em, the same
                 category, the weights needed; popular families win close calls

Metrics come from deck/data/fonts.json (Capsize measurements; see build_fonts.py) or, for a font
we don't know, from its own file read with fontTools (metrics_from_file).
"""
import json
import math
import re
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).with_name("data") / "fonts.json"

# Web-safe fonts Google Slides lists alongside Google Fonts.
SLIDES_BUILTIN = {"Arial", "Comic Sans MS", "Courier New", "Georgia", "Impact", "Times New Roman", "Trebuchet MS", "Verdana"}

# Stand-ins for common fonts Slides doesn't have. Metric-compatible ones (same widths, so text
# wraps the same) are marked exact. The rest match the look, not the metrics.
EQUIVALENTS = {
    # metric-compatible
    "helvetica": ("Arimo", True), "helvetica neue": ("Arimo", False), "arial nova": ("Arimo", False),
    "calibri": ("Carlito", True), "cambria": ("Caladea", True), "times": ("Tinos", True),
    "liberation sans": ("Arimo", True), "liberation serif": ("Tinos", True), "liberation mono": ("Cousine", True),
    "consolas": ("Inconsolata", False), "menlo": ("JetBrains Mono", False), "monaco": ("JetBrains Mono", False),
    "sf mono": ("JetBrains Mono", False), "sfmono-regular": ("JetBrains Mono", False), "ui-monospace": ("JetBrains Mono", False),
    # system UI stacks
    "-apple-system": ("Inter", False), "blinkmacsystemfont": ("Inter", False), "system-ui": ("Inter", False),
    "ui-sans-serif": ("Inter", False), "sf pro": ("Inter", False), "sf pro display": ("Inter", False), "sf pro text": ("Inter", False),
    "segoe ui": ("Open Sans", False), "segoe ui variable": ("Open Sans", False), "ui-serif": ("Source Serif 4", False),
    # commercial brand faces, by look
    "proxima nova": ("Montserrat", False), "gotham": ("Montserrat", False), "avenir": ("Nunito Sans", False),
    "avenir next": ("Nunito Sans", False), "futura": ("Jost", False), "futura pt": ("Jost", False), "gill sans": ("Lato", False),
    "circular": ("DM Sans", False), "circular std": ("DM Sans", False), "graphik": ("Inter", False), "söhne": ("Inter", False),
    "sohne": ("Inter", False), "gt america": ("Inter Tight", False), "gt walsheim": ("DM Sans", False), "akzidenz-grotesk": ("Inter", False),
    "neue haas grotesk": ("Inter", False), "neue haas unica": ("Inter", False), "univers": ("Roboto", False), "frutiger": ("Hind", False),
    "myriad pro": ("Source Sans 3", False), "myriad": ("Source Sans 3", False), "brandon grotesque": ("Josefin Sans", False),
    "din": ("Barlow", False), "din pro": ("Barlow", False), "din next": ("Barlow", False), "museo sans": ("Mulish", False),
    "national": ("Public Sans", False), "aktiv grotesk": ("Inter", False), "basier circle": ("DM Sans", False),
    "apercu": ("Work Sans", False), "maison neue": ("Inter", False), "sharp grotesk": ("Space Grotesk", False),
    "garamond": ("EB Garamond", False), "adobe garamond pro": ("EB Garamond", False), "baskerville": ("Libre Baskerville", False),
    "caslon": ("Libre Caslon Text", False), "minion pro": ("Crimson Pro", False), "minion": ("Crimson Pro", False),
    "tiempos": ("Source Serif 4", False), "tiempos text": ("Source Serif 4", False), "tiempos headline": ("Playfair Display", False),
    "gt sectra": ("Fraunces", False), "freight text": ("Crimson Pro", False), "chronicle display": ("Playfair Display", False),
    "didot": ("Playfair Display", False), "bodoni": ("Bodoni Moda", False), "palatino": ("EB Garamond", False),
    "palatino linotype": ("EB Garamond", False), "book antiqua": ("EB Garamond", False), "rockwell": ("Roboto Slab", False),
    "courier": ("Courier Prime", False), "lucida grande": ("Open Sans", False), "tahoma": ("PT Sans", False),
}

# Families that win near-ties: widely used, well hinted, full weight ranges.
POPULAR = {
    "Inter", "Inter Tight", "Roboto", "Open Sans", "Lato", "Montserrat", "Poppins", "Source Sans 3", "Nunito Sans", "Nunito",
    "Work Sans", "DM Sans", "Manrope", "IBM Plex Sans", "Plus Jakarta Sans", "Figtree", "Outfit", "Raleway", "Rubik", "Karla",
    "Mulish", "Barlow", "Archivo", "Space Grotesk", "Sora", "Urbanist", "Lexend", "Public Sans", "Red Hat Display", "Red Hat Text",
    "Noto Sans", "PT Sans", "Fira Sans", "Josefin Sans", "Jost", "League Spartan", "Oswald", "Bebas Neue", "Anton", "Overpass",
    "Arimo", "Hind", "Heebo", "Cabin", "Quicksand", "Geist", "Onest", "Instrument Sans", "Schibsted Grotesk", "Bricolage Grotesque",
    "Playfair Display", "Merriweather", "Lora", "Libre Baskerville", "EB Garamond", "Cormorant Garamond", "Crimson Pro",
    "Source Serif 4", "Noto Serif", "PT Serif", "DM Serif Display", "Fraunces", "Newsreader", "Spectral", "IBM Plex Serif",
    "Roboto Slab", "Zilla Slab", "Arvo", "Bitter", "Tinos", "Gelasio", "Instrument Serif", "Libre Caslon Text", "Bodoni Moda",
    "Space Mono", "JetBrains Mono", "IBM Plex Mono", "Roboto Mono", "Fira Code", "Source Code Pro", "Inconsolata", "Cousine",
    "Geist Mono", "DM Mono", "Courier Prime", "Caveat", "Dancing Script", "Pacifico", "Yellowtail",
}

DEFAULT_FOR = {"sans-serif": "Inter", "serif": "Source Serif 4", "monospace": "JetBrains Mono", "display": "Inter",
               "handwriting": "Caveat", "cursive": "Caveat", "fantasy": "Inter"}
GENERIC = {"sans-serif": "sans-serif", "serif": "serif", "monospace": "monospace", "cursive": "handwriting",
           "fantasy": "display", "system-ui": "sans-serif", "ui-sans-serif": "sans-serif", "ui-serif": "serif",
           "ui-monospace": "monospace", "ui-rounded": "sans-serif", "math": "serif", "emoji": None, "fangsong": "serif"}
NOISE = {"variable", "var", "vf", "web", "webfont", "regular", "normal", "book", "roman", "std", "pro", "text", "display",
         "medium", "semibold", "bold", "light", "thin", "black", "heavy", "extrabold", "extralight", "ultralight",
         "semi", "demi", "extra", "ultra", "italic"}
WEIGHT_WORDS = {"thin": 100, "hairline": 100, "extralight": 200, "ultralight": 200, "light": 300, "regular": 400, "book": 400,
                "normal": 400, "medium": 500, "semibold": 600, "demibold": 600, "bold": 700, "extrabold": 800,
                "ultrabold": 800, "black": 900, "heavy": 900}


def weight_from_name(name):
    """'Overpass SemiBold' → 600; None when the name carries no weight."""
    s = re.sub(r"[\s_-]+", "", clean(name))
    for word, w in sorted(WEIGHT_WORDS.items(), key=lambda kv: -len(kv[0])):
        if s.endswith(word):
            return w
    return None


@lru_cache(maxsize=1)
def catalog():
    d = json.loads(DATA.read_text())
    google = {f["family"].lower(): f for f in d["google"]}
    system = {f["family"].lower(): f for f in d["system"]}
    return google, system


def clean(name):
    """'"__Inter_d65c78"' → 'inter'; 'InterVariable' → 'inter variable'; 'Graphik-Web' → 'graphik web'."""
    s = str(name or "").strip().strip("'\"").strip()
    m = re.match(r"^__([A-Za-z0-9]+(?:_[A-Za-z0-9]+)*?)(?:_Fallback)?_[0-9a-f]{6}$", s)  # next/font
    if m:
        s = m.group(1).replace("_", " ")
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)  # camelCase
    s = re.sub(r"[-_]+", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def candidates(name):
    """The cleaned name, then shorter forms with trailing noise words removed."""
    raw = str(name or "").strip().strip("'\"").strip().lower()
    words = clean(name).split()
    out = [raw, " ".join(words)]
    while len(words) > 1 and words[-1] in NOISE:
        words = words[:-1]
        out.append(" ".join(words))
    if len(words) > 1 and words[-1] in {"sans", "serif"} and words[0] not in {"open", "source", "noto", "pt", "fira", "ibm"}:
        out.append(" ".join(words))
    return list(dict.fromkeys(out))


def _available(key):
    google, _ = catalog()
    if key in google:
        return google[key]["family"]
    for b in SLIDES_BUILTIN:
        if b.lower() == key:
            return b
    return None


def _distance(a, b):
    d = 0.0
    for k, scale in (("xh", 0.025), ("ch", 0.03), ("w", 0.03)):
        if k in a and k in b:
            d += ((a[k] - b[k]) / scale) ** 2
    return math.sqrt(d)


def nearest(metrics, category="sans-serif", weights=(400,), top=3):
    """Google families closest to the given metrics {xh, ch, w} (per em), same category, needed weights."""
    google, _ = catalog()
    rows = []
    for f in google.values():
        if "w" not in f or "xh" not in f:
            continue
        if category and f["cat"] != category and not (category == "display" and f["cat"] == "sans-serif"):
            continue
        missing = [w for w in weights if not any(abs(w - fw) <= 100 for fw in f["weights"])]
        d = _distance(metrics, f) + 1.5 * len(missing)
        rows.append((d - (0.6 if f["family"] in POPULAR else 0), d, f["family"]))
    rows.sort()
    return [{"family": fam, "score": round(1 / (1 + d), 3)} for _rank, d, fam in rows[:top]]


def match(name, category=None, weights=(400,), metrics=None):
    """One font name (not a stack) → {family, how, score, alternatives, source}."""
    google, system = catalog()
    src = str(name or "").strip().strip("'\"")
    gen = GENERIC.get(src.lower())
    if gen is not None and src.lower() not in EQUIVALENTS:
        fam = DEFAULT_FOR.get(gen, "Inter")
        return {"family": fam, "how": "generic", "score": 0.5, "source": src, "alternatives": []}
    keys = candidates(src)
    for k in keys:
        fam = _available(k)
        if fam:
            out = {"family": fam, "how": "available", "score": 1.0, "source": src, "alternatives": []}
            if weight_from_name(src) and k != keys[0]:
                out["weight"] = weight_from_name(src)
            return out
    for k in keys:
        if k in EQUIVALENTS:
            fam, exact = EQUIVALENTS[k]
            return {"family": fam, "how": "metric-compatible" if exact else "equivalent", "score": 0.95 if exact else 0.85,
                    "source": src, "alternatives": []}
    known = next((system[k] for k in keys if k in system), None) or next((google[k] for k in keys if k in google), None)
    m = metrics or (known and {k: known[k] for k in ("xh", "ch", "w") if k in known})
    cat = category or (known and known["cat"]) or "sans-serif"
    if m:
        near = nearest(m, cat, weights)
        if near:
            return {"family": near[0]["family"], "how": "nearest", "score": near[0]["score"], "source": src,
                    "alternatives": near[1:]}
    return {"family": DEFAULT_FOR.get(cat, "Inter"), "how": "default", "score": 0.3, "source": src, "alternatives": []}


def match_stack(stack, weights=(400,), metrics_for=None):
    """A CSS font-family stack → the best match. Each named family goes down the whole ladder in
    order, so a brand font's look-alike beats the system fallback after it ("Tiempos Headline,
    Georgia, serif" → a Tiempos stand-in, not Georgia). A family nothing is known about is skipped
    for the next one. The stack's generic family (serif, monospace...) sets the category.
    metrics_for(name) may supply metrics from the site's own font files."""
    names = [n.strip().strip("'\"") for n in re.split(r",(?![^(]*\))", str(stack or "")) if n.strip()]
    generic = next((GENERIC[n.lower()] for n in names if n.lower() in GENERIC and GENERIC[n.lower()]), None)
    tried = []
    for n in names:
        if n.lower() in GENERIC and n.lower() not in EQUIVALENTS:
            continue
        m = metrics_for(n) if metrics_for else None
        r = match(n, (m or {}).get("cat") or generic, weights, metrics=m)
        if r["how"] != "default":
            r.update(stack=names, tried=tried)
            return r
        tried.append(n)
    r = match(generic or "sans-serif")
    r.update(stack=names, tried=tried)
    return r


def metrics_from_file(data):
    """{xh, ch, w, cat, family, weight} from a font file's bytes (TTF/OTF/WOFF/WOFF2), via fontTools."""
    import io
    from fontTools.ttLib import TTFont
    f = TTFont(io.BytesIO(data), lazy=True)
    upm = f["head"].unitsPerEm
    os2 = f["OS/2"]
    out = {"w": round(os2.xAvgCharWidth / upm, 4), "weight": os2.usWeightClass}
    if getattr(os2, "sxHeight", 0):
        out["xh"] = round(os2.sxHeight / upm, 4)
        out["ch"] = round(os2.sCapHeight / upm, 4)
    # xAvgCharWidth in OS/2 v3+ averages all glyphs; recompute over lowercase a–z like Capsize when possible.
    try:
        cmap, hmtx = f.getBestCmap(), f["hmtx"]
        widths = [hmtx[cmap[ord(c)]][0] for c in "abcdefghijklmnopqrstuvwxyz" if ord(c) in cmap]
        if widths:
            freq = {"a": .0668, "b": .0122, "c": .0228, "d": .0348, "e": .1039, "f": .0182, "g": .0165, "h": .0499, "i": .057,
                    "j": .0013, "k": .0063, "l": .0329, "m": .0197, "n": .0552, "o": .0614, "p": .0158, "q": .0008, "r": .049,
                    "s": .0518, "t": .0741, "u": .0225, "v": .008, "w": .0193, "x": .0012, "y": .0161, "z": .0006}
            tot = sum(freq[c] for c in freq if ord(c) in cmap)
            out["w"] = round(sum(hmtx[cmap[ord(c)]][0] * freq[c] for c in freq if ord(c) in cmap) / tot / upm, 4)
    except Exception:  # noqa: BLE001 - keep the OS/2 average
        pass
    panose = getattr(os2, "panose", None)
    fam = getattr(panose, "bFamilyType", 0) if panose else 0
    serif = getattr(panose, "bSerifStyle", 0) if panose else 0
    if getattr(panose, "bProportion", 0) == 9:
        out["cat"] = "monospace"
    elif fam == 3:
        out["cat"] = "handwriting"
    elif fam == 4:
        out["cat"] = "display"
    elif fam == 2 and serif:
        out["cat"] = "sans-serif" if serif >= 11 else "serif"
    name = f["name"].getDebugName(1)
    if name:
        out["family"] = name
    return out
