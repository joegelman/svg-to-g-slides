"""Text fitting: wrap with real glyph widths, pick the largest type step that fits a box.

A block is a list of paragraphs; a paragraph is {"runs": [(text, {"bold": bool, "italic": bool})],
"bullet": level or None}. Inline **bold** in plain strings becomes bold runs (see parse()).
"""
import math
import re
from dataclasses import dataclass, field

from .fontfiles import face

BULLET_INDENT = 0.95  # em: text indent of a first-level bullet
SAFETY_EXACT, SAFETY_ESTIMATE = 0.99, 0.95  # kerned widths: within 0.1% (Inter) to 0.5% (Overpass) of Slides


@dataclass
class Style:
    family: str
    weight: int = 400
    size: float = 18
    lh: float = 1.3          # line pitch in em (CSS line-height)
    tracking: float = 0.0    # em
    case: str = "none"       # none | upper
    space: float = 0.5       # paragraph spacing before, in em (not before the first)
    bold_weight: int = 700

    def at(self, size):
        s = Style(**self.__dict__)
        s.size = size
        return s


def parse(text):
    """'Fast **and** small' → [("Fast ", {}), ("and", {"bold": True}), (" small", {})]."""
    out = []
    for i, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            out.append((part, {"bold": True} if i % 2 else {}))
    return out or [("", {})]


def paragraphs(content):
    """str | [str | {"text", "sub": [...]}] → paragraphs. Lists become bullets (two levels)."""
    if content is None:
        return []
    if isinstance(content, str):
        return [{"runs": parse(p), "bullet": None} for p in content.split("\n") if p.strip()] or []
    paras = []
    for item in content:
        if isinstance(item, dict):
            paras.append({"runs": parse(item.get("text", "")), "bullet": 0})
            for sub in item.get("sub") or []:
                paras.append({"runs": parse(sub), "bullet": 1})
        else:
            paras.append({"runs": parse(item), "bullet": 0})
    return paras


def plain(paras):
    return "\n".join("".join(t for t, _ in p["runs"]) for p in paras)


def _tokens(runs, style):
    """Words with their widths at 1 pt, keeping the run style; spaces separately."""
    toks = []
    for text, st in runs:
        if style.case == "upper":
            text = text.upper()
        f = face(style.family, style.bold_weight if st.get("bold") else style.weight, bool(st.get("italic")))
        for piece in re.split(r"( )", text):
            if piece:
                toks.append((piece, f.width(piece, 1.0, 0) + style.tracking * len(piece), f.exact))
    return toks


def wrap_lines(runs, style, width):
    """Number of lines and the widest line (pt) for one paragraph at style.size in a box width (pt)."""
    toks = _tokens(runs, style)
    exact = all(t[2] for t in toks) if toks else True
    limit = width * (SAFETY_EXACT if exact else SAFETY_ESTIMATE)
    s = style.size
    lines, cur, ink, widest = 1, 0.0, 0.0, 0.0
    for word, w1, _ in toks:
        w = w1 * s
        if word == " ":
            cur += w
            continue
        if ink and cur + w > limit:
            widest = max(widest, ink)
            lines += 1
            cur = 0.0
        while w > limit:  # a word longer than the line breaks anywhere
            lines += 1
            w -= limit
        cur += w
        ink = cur
    widest = max(widest, ink)
    return lines, widest


def measure(paras, style, width):
    """Height (pt) and line count of a block at style.size."""
    pitch = style.lh * style.size
    h, n = 0.0, 0
    for i, p in enumerate(paras):
        indent = (BULLET_INDENT * (1 + (p.get("bullet") or 0)) * style.size) if p.get("bullet") is not None else 0
        lines, _ = wrap_lines(p["runs"], style, width - indent)
        n += lines
        h += lines * pitch + (style.space * style.size if i else 0)
    return h, n


@dataclass
class Fit:
    size: float
    height: float
    lines: int
    fits: bool
    budget: int = 0           # characters that would fit at the smallest size, when it doesn't fit
    chars: int = 0
    notes: list = field(default_factory=list)


def fit(paras, style, width, height, sizes, max_lines=None):
    """Largest size in sizes (any order) at which the block fits width × height (and max_lines)."""
    sizes = sorted(set(sizes), reverse=True)
    chars = len(plain(paras))
    for s in sizes:
        h, n = measure(paras, style.at(s), width)
        if h <= height + 0.5 and (max_lines is None or n <= max_lines):
            return Fit(s, h, n, True, chars=chars)
    s = sizes[-1]
    h, n = measure(paras, style.at(s), width)
    cap_lines = max(1, math.floor((height + 0.5) / (style.lh * s)))
    if max_lines:
        cap_lines = min(cap_lines, max_lines)
    budget = int(chars * min(1.0, cap_lines / max(n, 1)) * 0.95)
    return Fit(s, h, n, False, budget=budget, chars=chars)


def fit_group(blocks, style, width, height, sizes, max_lines=None):
    """One size for several blocks of the same role (card bodies, step labels): the largest that fits all."""
    sizes = sorted(set(sizes), reverse=True)
    for s in sizes:
        res = [fit(b, style, width, height, [s], max_lines) for b in blocks]
        if all(r.fits for r in res):
            return s, res
    s = sizes[-1]
    return s, [fit(b, style, width, height, [s], max_lines) for b in blocks]


def text_width(text, style):
    toks = _tokens(parse(text), style)
    return sum(w for _, w, _ in toks) * style.size
