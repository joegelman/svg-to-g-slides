"""CSS colors → sRGB hex, and the color math themes need: OKLCH for distances, tints and hue
shifts; WCAG contrast for text."""
import math
import re

NAMED = {
    "black": "000000", "silver": "c0c0c0", "gray": "808080", "grey": "808080", "white": "ffffff", "maroon": "800000",
    "red": "ff0000", "purple": "800080", "fuchsia": "ff00ff", "magenta": "ff00ff", "green": "008000", "lime": "00ff00",
    "olive": "808000", "yellow": "ffff00", "navy": "000080", "blue": "0000ff", "teal": "008080", "aqua": "00ffff",
    "cyan": "00ffff", "orange": "ffa500", "aliceblue": "f0f8ff", "antiquewhite": "faebd7", "aquamarine": "7fffd4",
    "azure": "f0ffff", "beige": "f5f5dc", "bisque": "ffe4c4", "blanchedalmond": "ffebcd", "blueviolet": "8a2be2",
    "brown": "a52a2a", "burlywood": "deb887", "cadetblue": "5f9ea0", "chartreuse": "7fff00", "chocolate": "d2691e",
    "coral": "ff7f50", "cornflowerblue": "6495ed", "cornsilk": "fff8dc", "crimson": "dc143c", "darkblue": "00008b",
    "darkcyan": "008b8b", "darkgoldenrod": "b8860b", "darkgray": "a9a9a9", "darkgrey": "a9a9a9", "darkgreen": "006400",
    "darkkhaki": "bdb76b", "darkmagenta": "8b008b", "darkolivegreen": "556b2f", "darkorange": "ff8c00",
    "darkorchid": "9932cc", "darkred": "8b0000", "darksalmon": "e9967a", "darkseagreen": "8fbc8f", "darkslateblue": "483d8b",
    "darkslategray": "2f4f4f", "darkslategrey": "2f4f4f", "darkturquoise": "00ced1", "darkviolet": "9400d3",
    "deeppink": "ff1493", "deepskyblue": "00bfff", "dimgray": "696969", "dimgrey": "696969", "dodgerblue": "1e90ff",
    "firebrick": "b22222", "floralwhite": "fffaf0", "forestgreen": "228b22", "gainsboro": "dcdcdc", "ghostwhite": "f8f8ff",
    "gold": "ffd700", "goldenrod": "daa520", "greenyellow": "adff2f", "honeydew": "f0fff0", "hotpink": "ff69b4",
    "indianred": "cd5c5c", "indigo": "4b0082", "ivory": "fffff0", "khaki": "f0e68c", "lavender": "e6e6fa",
    "lavenderblush": "fff0f5", "lawngreen": "7cfc00", "lemonchiffon": "fffacd", "lightblue": "add8e6", "lightcoral": "f08080",
    "lightcyan": "e0ffff", "lightgoldenrodyellow": "fafad2", "lightgray": "d3d3d3", "lightgrey": "d3d3d3",
    "lightgreen": "90ee90", "lightpink": "ffb6c1", "lightsalmon": "ffa07a", "lightseagreen": "20b2aa",
    "lightskyblue": "87cefa", "lightslategray": "778899", "lightslategrey": "778899", "lightsteelblue": "b0c4de",
    "lightyellow": "ffffe0", "limegreen": "32cd32", "linen": "faf0e6", "mediumaquamarine": "66cdaa", "mediumblue": "0000cd",
    "mediumorchid": "ba55d3", "mediumpurple": "9370db", "mediumseagreen": "3cb371", "mediumslateblue": "7b68ee",
    "mediumspringgreen": "00fa9a", "mediumturquoise": "48d1cc", "mediumvioletred": "c71585", "midnightblue": "191970",
    "mintcream": "f5fffa", "mistyrose": "ffe4e1", "moccasin": "ffe4b5", "navajowhite": "ffdead", "oldlace": "fdf5e6",
    "olivedrab": "6b8e23", "orangered": "ff4500", "orchid": "da70d6", "palegoldenrod": "eee8aa", "palegreen": "98fb98",
    "paleturquoise": "afeeee", "palevioletred": "db7093", "papayawhip": "ffefd5", "peachpuff": "ffdab9", "peru": "cd853f",
    "pink": "ffc0cb", "plum": "dda0dd", "powderblue": "b0e0e6", "rebeccapurple": "663399", "rosybrown": "bc8f8f",
    "royalblue": "4169e1", "saddlebrown": "8b4513", "salmon": "fa8072", "sandybrown": "f4a460", "seagreen": "2e8b57",
    "seashell": "fff5ee", "sienna": "a0522d", "skyblue": "87ceeb", "slateblue": "6a5acd", "slategray": "708090",
    "slategrey": "708090", "snow": "fffafa", "springgreen": "00ff7f", "steelblue": "4682b4", "tan": "d2b48c",
    "thistle": "d8bfd8", "tomato": "ff6347", "turquoise": "40e0d0", "violet": "ee82ee", "wheat": "f5deb3",
    "whitesmoke": "f5f5f5", "yellowgreen": "9acd32",
}

_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?"


def _clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb_to_hex(r, g, b):
    return "#" + "".join(f"{round(_clamp(v) * 255):02X}" for v in (r, g, b))


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def oklab_to_rgb(L, a, b):
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    g = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    bb = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_
    return _gam(_clamp(r)), _gam(_clamp(g)), _gam(_clamp(bb))


def rgb_to_oklab(r, g, b):
    r, g, b = _lin(r), _lin(g), _lin(b)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklch(hexc):
    L, a, b = rgb_to_oklab(*hex_to_rgb(hexc))
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def from_oklch(L, C, H):
    # Reduce chroma until the color is inside sRGB, so hue and lightness hold.
    for _ in range(40):
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l_ = L + 0.3963377774 * a + 0.2158037573 * b
        m_ = L - 0.1055613458 * a - 0.0638541728 * b
        s_ = L - 0.0894841775 * a - 1.2914855480 * b
        l3, m3, s3 = l_ ** 3, m_ ** 3, s_ ** 3
        rgb = (4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3,
               -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3,
               -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3)
        if all(-0.001 <= v <= 1.001 for v in rgb):
            return rgb_to_hex(*(_gam(_clamp(v)) for v in rgb))
        C *= 0.92
    return rgb_to_hex(*oklab_to_rgb(L, 0, 0))


def distance(h1, h2):
    a, b = rgb_to_oklab(*hex_to_rgb(h1)), rgb_to_oklab(*hex_to_rgb(h2))
    return math.dist(a, b)


def luminance(hexc):
    r, g, b = (_lin(c) for c in hex_to_rgb(hexc))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(h1, h2):
    a, b = sorted((luminance(h1), luminance(h2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def is_neutral(hexc, limit=0.035):
    return oklch(hexc)[1] < limit


def _hsl(h, s, l):
    h = (h % 360) / 360
    def f(n):
        k = (n + h * 12) % 12
        return l - s * min(l, 1 - l) * max(-1, min(k - 3, 9 - k, 1))
    return f(0), f(8), f(4)


def _pct_or(x, scale):
    x = x.strip()
    return float(x[:-1]) / 100 if x.endswith("%") else float(x) / scale


def _hue(x):
    x = x.strip().lower()
    for unit, k in (("deg", 1), ("grad", 0.9), ("rad", 180 / math.pi), ("turn", 360)):
        if x.endswith(unit):
            return float(x[: -len(unit)]) * k
    return float(x)


def parse(value, current=None):
    """A CSS color → ('#RRGGBB', alpha) or None. Handles hex, rgb(a), hsl(a), hwb, lab, lch, oklab,
    oklch, color(srgb ...), named colors, transparent and currentColor."""
    v = str(value or "").strip().lower()
    if not v:
        return None
    if v == "transparent":
        return None
    if v == "currentcolor":
        return (current, 1.0) if current else None
    if v in NAMED:
        return "#" + NAMED[v].upper(), 1.0
    m = re.fullmatch(r"#([0-9a-f]{3,8})", v)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return "#" + h[:6].upper(), a
    m = re.fullmatch(r"(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\((.*)\)", v)
    if not m:
        return None
    fn, body = m.group(1), m.group(2)
    if fn == "color":
        parts = body.split()
        if not parts or parts[0] not in ("srgb", "display-p3", "srgb-linear"):
            return None
        body, fn = " ".join(parts[1:]), "color-" + parts[0]
    body = body.replace(",", " ")
    alpha = 1.0
    if "/" in body:
        body, a = body.split("/", 1)
        try:
            alpha = _pct_or(a, 1)
        except ValueError:
            alpha = 1.0
    p = body.split()
    if len(p) < 3:
        return None
    if fn in ("rgba", "hsla") and len(p) == 4:
        alpha = _pct_or(p[3], 1)
    p = [x for x in p[:3]]
    try:
        if fn in ("rgb", "rgba"):
            rgb = tuple(_pct_or(x, 255) for x in p)
        elif fn in ("hsl", "hsla"):
            rgb = _hsl(_hue(p[0]), _pct_or(p[1], 100), _pct_or(p[2], 100))
        elif fn == "hwb":
            h, w, bl = _hue(p[0]), _pct_or(p[1], 100), _pct_or(p[2], 100)
            if w + bl >= 1:
                g = w / (w + bl)
                rgb = (g, g, g)
            else:
                rgb = tuple(c * (1 - w - bl) + w for c in _hsl(h, 1, 0.5))
        elif fn == "oklab":
            rgb = oklab_to_rgb(_pct_or(p[0], 1), _pct_or(p[1], 1 / 0.4) if p[1].endswith("%") else float(p[1]),
                               _pct_or(p[2], 1 / 0.4) if p[2].endswith("%") else float(p[2]))
        elif fn == "oklch":
            L = _pct_or(p[0], 1)
            C = float(p[1][:-1]) / 100 * 0.4 if p[1].endswith("%") else float(p[1])
            H = 0.0 if p[2] == "none" else _hue(p[2])
            return from_oklch(L, C, H), alpha
        elif fn in ("lab", "lch"):
            L = float(p[0].rstrip("%"))
            if fn == "lab":
                a, b = float(p[1].rstrip("%")), float(p[2].rstrip("%"))
            else:
                C, H = float(p[1].rstrip("%")), 0.0 if p[2] == "none" else _hue(p[2])
                a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
            rgb = _cielab_to_rgb(L, a, b)
        elif fn.startswith("color-"):
            vals = [_pct_or(x, 1) for x in p]
            rgb = tuple(_gam(x) for x in vals) if fn == "color-srgb-linear" else tuple(vals)
        else:
            return None
    except (ValueError, ZeroDivisionError):
        return None
    return rgb_to_hex(*rgb), alpha


def _cielab_to_rgb(L, a, b):
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    def f(t):
        return t ** 3 if t ** 3 > 0.008856 else (t - 16 / 116) / 7.787
    X, Y, Z = 0.96422 * f(fx), 1.0 * f(fy), 0.82521 * f(fz)  # D50
    # D50 → D65 (Bradford), then XYZ → linear sRGB
    X, Y, Z = (0.9555766 * X - 0.0230393 * Y + 0.0631636 * Z, -0.0282895 * X + 1.0099416 * Y + 0.0210077 * Z,
               0.0122982 * X - 0.0204830 * Y + 1.3299098 * Z)
    r = 3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z
    g = -0.9692660 * X + 1.8760108 * Y + 0.0415560 * Z
    bb = 0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z
    return tuple(_gam(_clamp(c)) for c in (r, g, bb))


def over(hexc, alpha, bg="#FFFFFF"):
    """A translucent color as it shows on bg."""
    if alpha >= 0.999:
        return hexc
    a, b = hex_to_rgb(hexc), hex_to_rgb(bg)
    return rgb_to_hex(*(x * alpha + y * (1 - alpha) for x, y in zip(a, b)))


def readable_on(bg, prefer=("#1C1E22", "#FFFFFF")):
    """The first preferred color with WCAG AA contrast (4.5:1) on bg, else whichever is higher."""
    for c in prefer:
        if contrast(c, bg) >= 4.5:
            return c
    return max(prefer, key=lambda c: contrast(c, bg))
