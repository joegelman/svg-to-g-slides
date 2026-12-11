"""The base layout set. Each layout turns one slide's content into positioned elements, fitting text
with the real fonts and falling back to other variants before it gives up and reports a character budget.

Elements are dicts for pptx_out.Deck.render: text, rect, line, svg, image. Units are points on the
theme's grid (720 × 405 by default).
"""
import math

from . import color as C
from . import theme as T
from .fit import Style, fit, fit_group, paragraphs, parse, plain, measure, text_width

LAYOUT_NAMES = ["cover", "section", "statement", "bullets", "two_column", "text_image", "stats", "cards",
                "process", "comparison", "quote", "agenda", "chart", "closing", "table"]
VARIANTS = {"cover": ["plain", "split"], "cards": ["columns", "grid", "rows"], "text_image": ["right", "left"],
            "process": ["line", "grid"], "stats": ["row"], "bullets": ["plain", "aside"]}


class Ctx:
    """What a layout needs: theme, writer (styles, colors), grid helpers, assets and the deck title size."""

    def __init__(self, deck, theme, title_size, icon=None, image=None):
        self.deck, self.theme, self.title_size = deck, theme, title_size
        g = theme["grid"]
        self.W, self.H, self.m = g["width"], g["height"], g["margin"]
        self.cols, self.gut = g["columns"], g["gutter"]
        self.cw = (self.W - 2 * self.m - (self.cols - 1) * self.gut) / self.cols
        self.sz = theme["type"]["sizes"]
        self.min = theme["type"].get("min", 11)
        self.radius = theme.get("radius", 8)
        self.icon_fn, self.image_fn = icon, image
        from .grid import Grid
        self.grid = Grid.for_theme(theme)
        # Content ends at the grid's type area; sources and notes hang in the bottom margin below it.
        self.area_bottom = self.grid.area[1] + self.grid.area[3]
        self.bottom = self.area_bottom
        bg, tx = deck.hexof("background"), deck.hexof("text")
        self.rule = _mix(tx, bg, 0.16)
        self.muted = _mix(tx, bg, 0.62) if C.contrast(_mix(tx, bg, 0.62), bg) >= 4.5 else deck.hexof("text2")

    # grid
    def col(self, start, span):
        x = self.m + start * (self.cw + self.gut)
        return x, span * self.cw + (span - 1) * self.gut

    @property
    def inner(self):
        return self.W - 2 * self.m

    # styles
    def heading(self, size, weight=None):
        st = self.deck.style("heading", size, weight)
        if size <= self.sz["subheading"]:  # smaller headings run to several lines: give them air
            st.lh = max(st.lh, 1.2)
        if size < self.title_size - 0.5:
            st = self._tieable(st)
        return st

    def _tieable(self, st):
        """Text below title size sits in body placeholders, tied to the master's body font. When the heading and
        body families are the same, round the weight to regular or bold: a SemiBold is only reachable as
        "Family SemiBold", which pins the run to that name. Measured at the weight it will be written in."""
        if st.family == self.theme["fonts"]["body"]["family"] and st.weight not in (400, 700):
            st.weight = 700 if st.weight >= 600 else 400
            st.bold_weight = 700
        return st

    def body(self, size, weight=None):
        return self.deck.style("body", size, weight)

    def eyebrow_style(self):
        """Small labels (sidebar titles, column heads, trackers): as typed, no capitals or letter-spacing
        (unslop: an all-caps kicker on slide after slide reads as machine-made)."""
        f = self.theme["fonts"]["heading"]
        w = T._available_weight(f["family"], max(600, f.get("weight", 400)))
        s = Style(family=f["family"], weight=w, size=max(self.min, self.sz["caption"]), lh=1.2, tracking=0.0, case="none")
        return self._tieable(s)

    def readable(self, style, width, min_chars=18):
        """Largest size at which a line of this width holds about min_chars characters of running text.
        It can bring text down to the theme's small size, never below it: smaller than that is fit()'s call."""
        from .fontfiles import face
        em = face(style.family, style.weight).width("the quick brown fox jumps over the lazy dog", 1) / 43
        return max(width / (min_chars * em), self.sz["small"])

    def sizes(self, *names, floor=None):
        lo = floor or self.min
        sz = dict(self.sz)
        sz["display2"] = round(self.sz["title"] * self.theme["type"].get("ratio", 1.25))
        if "display" in names:
            names = names + ("display2",)
        return sorted({sz[n] for n in names if sz.get(n, 0) >= lo and sz[n] <= sz["display"]} | ({lo} if floor else set()), reverse=True)

    # colors
    def emphasis(self):
        """Background and text roles for section and closing slides: the deep brand color on light themes;
        on dark themes the accent (or the second surface) with the theme's text."""
        if not self.theme.get("dark"):
            return "text2", "background"
        for bg in ("accent1", "background2"):
            if C.contrast(self.deck.hexof("text"), self.deck.hexof(bg)) >= 4.5:
                return bg, "text"
        return "background2", "text"

    def on(self, bg_role, *roles, need=3.0):
        """First role readable on the background role (contrast ≥ need), else text or background."""
        bg = self.deck.hexof(bg_role)
        for r in roles:
            if C.contrast(self.deck.hexof(r) if r in ("text", "background", "text2", "background2", "link") or r.startswith("accent") else r, bg) >= need:
                return r
        return "text" if C.contrast(self.deck.hexof("text"), bg) >= C.contrast(self.deck.hexof("background"), bg) else "background"


def _mix(a, b, t):
    pa, pb = C.parse(a)[0], C.parse(b)[0]
    ca = [int(pa[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(pb[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(ca, cb))


def text(paras, style, x, y, w, h, color="text", align="left", anchor="top", placeholder=None, name=None, **kw):
    return {"kind": "text", "paras": paras, "style": style, "x": x, "y": y, "w": w, "h": h, "color": color,
            "align": align, "anchor": anchor, "placeholder": placeholder, "name": name, **kw}


class Out:
    """Elements and warnings for one slide."""

    def __init__(self, ctx, n):
        self.ctx, self.n = ctx, n
        self.el, self.warn, self.info, self.notes = [], [], {}, []

    def add(self, *els):
        self.el.extend(els)

    def small(self, size, blocks, style, width, height, what):
        """Note when a group of texts had to go below the theme's small size, with the budget at that size."""
        want = self.ctx.sz["small"]
        if size < want - 0.5:
            over = [f for f in (fit(b, style, width, height, [want]) for b in blocks) if not f.fits]
            if over:
                longest = max(over, key=lambda f: f.chars - f.budget)
                self.notes.append(f"slide {self.n}, {what}: set at {size:g} pt to fit; at {want:g} pt each fits about "
                                  f"{longest.budget} characters (longest is {longest.chars}).")

    def check(self, f, what):
        if not f.fits:
            self.warn.append(f"slide {self.n}, {what}: {f.chars} characters; about {f.budget} fit at {f.size:g} pt. Cut it or split the slide.")
        return f


# ---------------------------------------------------------------- shared parts

def header(ctx, out, s, width=None, top=None, color="text", eyebrow_color=None, placeholder="title"):
    """Eyebrow, title (deck title size, ≤ 2 lines) and lead. Returns the y where content can start."""
    x, w = ctx.m, width or ctx.inner
    y = top if top is not None else 30
    if s.get("eyebrow"):
        es = ctx.eyebrow_style()
        out.add(text(paragraphs(s["eyebrow"]), es, x, y, w, es.size * 1.2 + 2, color=eyebrow_color or ctx.on("background", "accent1", "text2"), name="Eyebrow"))
        y += es.size * 1.2 + 8
    if s.get("title"):
        hs = ctx.heading(ctx.title_size)
        paras = paragraphs(s["title"])
        f = out.check(fit(paras, hs, w, hs.lh * ctx.title_size * 2 + 1, [ctx.title_size], max_lines=2), "title")
        out.add(text(paras, hs.at(f.size), x, y, w, f.height + 2, color=color, placeholder=placeholder, name="Title"))
        y += f.height
    if s.get("lead"):
        bs = ctx.body(ctx.sz["subheading"] if ctx.sz["subheading"] <= 22 else 20)
        paras = paragraphs(s["lead"])
        f = out.check(fit(paras, bs, min(w, ctx.col(0, 10)[1]), bs.lh * bs.size * 2 + 1, ctx.sizes("subheading", "body"), max_lines=2), "lead")
        y += 8
        out.add(text(paras, bs.at(f.size), x, y, min(w, ctx.col(0, 10)[1]), f.height + 2, color="text2" if color == "text" else color, name="Lead"))
        y += f.height
    return y + 24


def icon(ctx, name, x, y, size, color="accent1", align="left"):
    if not name or not ctx.icon_fn:
        return None
    hx = ctx.deck.hexof(color)
    svg = ctx.icon_fn(name, hx)
    if not svg:
        return None
    return {"kind": "svg", "svg": svg, "x": x, "y": y, "w": size, "h": size, "recolor": {hx: color}, "align": align, "name": f"Icon {name}"}


def image(ctx, out, src, what):
    if not src:
        return None
    data = ctx.image_fn(src) if ctx.image_fn else None
    if not data:
        out.warn.append(f"slide {out.n}, {what}: couldn't load the image {str(src)[:80]}; laid out without it.")
    return data


def logo(ctx, x, y, h, maxw=150):
    lg = ctx.theme.get("logo") or {}
    if not lg.get("svg"):
        return None
    return {"kind": "svg", "svg": lg["svg"], "x": x, "y": y, "w": maxw, "h": h, "align": "left", "name": "Logo"}


# ---------------------------------------------------------------- layouts

def cover(ctx, s, n, variant=None):
    out = Out(ctx, n)
    variant = variant or ("split" if s.get("image") else "plain")
    img = image(ctx, out, s.get("image"), "cover image") if variant == "split" else None
    if variant == "split" and not img:
        variant = "plain"
    out.info["variant"] = variant
    span = 6 if variant == "split" else 11
    x, w = ctx.col(0, span)
    if variant == "split":
        w -= 8
        out.add({"kind": "image", "data": img, "x": ctx.W / 2 + 8, "y": 0, "w": ctx.W / 2 - 8, "h": ctx.H, "name": "Cover image"})
    lg = logo(ctx, ctx.m, ctx.m, 22)
    if lg:
        out.add(lg)
    sub = paragraphs(s.get("subtitle") or s.get("lead") or "")
    bs = ctx.body(ctx.sz["subheading"])
    fs = out.check(fit(sub, bs, w, bs.lh * bs.size * 3, ctx.sizes("subheading", "body"), max_lines=3), "subtitle") if sub else None
    es = ctx.eyebrow_style()
    eh = es.size * 1.2 + 12 if s.get("eyebrow") else 0
    ms = ctx.body(ctx.sz["small"])
    top_min = ctx.m + (40 if ctx.theme.get("logo") else 0)
    bottom_max = ctx.H - ctx.m - (ms.size * ms.lh + 20 if s.get("meta") else 0)
    room = bottom_max - top_min - eh - 20 - (14 + fs.height if fs else 0)
    hs = ctx.heading(ctx.sz["display"])
    tp = paragraphs(s.get("title", ""))
    ft = out.check(fit(tp, hs, w, min(room, hs.lh * ctx.sz["display"] * 3), ctx.sizes("display", "title", "heading", "subheading"), max_lines=3), "title")
    block = eh + 20 + ft.height + (14 + fs.height if fs else 0)
    top = max(top_min, top_min + (bottom_max - top_min - block) / 2)
    y = top
    if s.get("eyebrow"):
        out.add(text(paragraphs(s["eyebrow"]), es, x, y, w, es.size * 1.2 + 2, color=ctx.on("background", "accent1", "text2"), name="Eyebrow"))
        y += eh
    out.add({"kind": "rect", "x": x, "y": y, "w": 40, "h": 5, "fill": "accent1", "radius": 2.5, "name": "Accent rule"})
    y += 20
    out.add(text(tp, hs.at(ft.size), x, y, w, ft.height + 2, placeholder="title", name="Title"))
    y += ft.height + 14
    if fs:
        out.add(text(sub, bs.at(fs.size), x, y, w, fs.height + 2, color="text2", placeholder="subtitle", name="Subtitle"))
    if s.get("meta"):
        ms = ctx.body(ctx.sz["small"])
        out.add(text(paragraphs(s["meta"]), ms, x, ctx.H - ctx.m - ms.size * ms.lh, w, ms.size * ms.lh + 2, color="text2", name="Meta"))
    if ft.height > hs.lh * ft.size * 2 + 1 and ft.size < ctx.sz["display"]:
        pass
    return out


def section(ctx, s, n, variant=None):
    out = Out(ctx, n)
    ebg, efg = ctx.emphasis()
    out.info["background"] = ebg
    x, w = ctx.col(0, 10)
    hs = ctx.heading(ctx.sz["display"])
    tp = paragraphs(s.get("title", ""))
    ft = out.check(fit(tp, hs, w, hs.lh * ctx.sz["display"] * 3, ctx.sizes("display", "title", "heading"), max_lines=3), "title")
    sub = paragraphs(s.get("lead") or s.get("subtitle") or "")
    bs = ctx.body(ctx.sz["body"])
    fs = fit(sub, bs, w, bs.lh * bs.size * 2, ctx.sizes("body", "small"), max_lines=2) if sub else None
    bottom = ctx.H - ctx.m - 12
    y = bottom - (fs.height + 12 if fs else 0) - ft.height
    num = s.get("number")
    if num is not None or s.get("eyebrow"):
        es = ctx.eyebrow_style() if s.get("eyebrow") else ctx.heading(ctx.sz["subheading"])
        if s.get("eyebrow"):
            label = s["eyebrow"]
        elif isinstance(num, (int, float)) or str(num).isdigit():
            label = f"{int(num):02d}"
        else:
            label = str(num)
        out.add(text(paragraphs(label), es, x, y - es.size * 1.2 - 14, w, es.size * 1.2 + 2,
                     color=ctx.on(ebg, "accent1", "background2", efg), name="Eyebrow"))
    out.add(text(tp, hs.at(ft.size), x, y, w, ft.height + 2, color=efg, placeholder="title", name="Title"))
    if fs:
        out.add(text(sub, bs.at(fs.size), x, y + ft.height + 12, w, fs.height + 2, color=ctx.on(ebg, "background2", efg, need=4.5), name="Subtitle"))
    return out


def statement(ctx, s, n, variant=None):
    out = Out(ctx, n)
    x, w = ctx.col(0, 10)
    hs = ctx.heading(ctx.sz["title"])
    tp = paragraphs(s.get("statement") or s.get("title", ""))
    ft = out.check(fit(tp, hs, w, ctx.H - 2 * ctx.m - 80, ctx.sizes("display", "title", "heading"), max_lines=4), "statement")
    sup = paragraphs(s.get("support") or s.get("body") or "")
    bs = ctx.body(ctx.sz["body"])
    fs = fit(sup, bs, ctx.col(0, 8)[1], bs.lh * bs.size * 3, ctx.sizes("body", "small"), max_lines=3) if sup else None
    es = ctx.eyebrow_style()
    block = (es.size * 1.2 + 14 if s.get("eyebrow") else 0) + ft.height + (20 + fs.height if fs else 0)
    y = (ctx.H - block) / 2
    if s.get("eyebrow"):
        out.add(text(paragraphs(s["eyebrow"]), es, x, y, w, es.size * 1.2 + 2, color=ctx.on("background", "accent1", "text2"), name="Eyebrow"))
        y += es.size * 1.2 + 14
    out.add(text(tp, hs.at(ft.size), x, y, w, ft.height + 2, placeholder="title", name="Statement"))
    y += ft.height + 20
    if fs:
        out.add(text(sup, bs.at(fs.size), x, y, ctx.col(0, 8)[1], fs.height + 2, color="text2", name="Support"))
    return out


def _body_block(ctx, out, content, x, y, w, h, what, sizes=None, color="text"):
    paras = paragraphs(content)
    bs = ctx.body(ctx.sz["body"])
    f = out.check(fit(paras, bs, w, h, sizes or ctx.sizes("body", "small")), what)
    out.add(text(paras, bs.at(f.size), x, y, w, min(h, f.height + 4), color=color, name=what.capitalize()))
    return f


def bullets(ctx, s, n, variant=None):
    out = Out(ctx, n)
    aside = s.get("aside") or s.get("image") or s.get("icon")
    variant = "aside" if aside else "plain"
    out.info["variant"] = variant
    top = header(ctx, out, s)
    bottom = ctx.bottom
    x, w = ctx.col(0, 8 if aside else 9)
    if aside:
        w -= 8
    content = s.get("bullets") if s.get("bullets") is not None else s.get("body")
    _body_block(ctx, out, content, x, top, w, bottom - top, "body")
    if aside:
        ax, aw = ctx.col(8, 4)
        ax, aw = ax + 8, aw - 8
        if s.get("image"):
            img = image(ctx, out, s["image"], "image")
            if img:
                out.add({"kind": "image", "data": img, "x": ax, "y": top, "w": aw, "h": bottom - top, "radius": ctx.radius, "name": "Image"})
        elif s.get("aside"):
            pad = 18
            ps = ctx.heading(ctx.sz["body"])
            paras = paragraphs(s["aside"])
            f = out.check(fit(paras, ps, aw - 2 * pad, bottom - top - 2 * pad - (40 if s.get("icon") else 0), ctx.sizes("body", "small")), "aside")
            hgt = f.height + 2 * pad + (40 if s.get("icon") else 0)
            out.add({"kind": "rect", "x": ax, "y": top, "w": aw, "h": hgt, "fill": "background2", "radius": ctx.radius, "name": "Aside panel"})
            yy = top + pad
            ic = icon(ctx, s.get("icon"), ax + pad, yy, 26)
            if ic:
                out.add(ic)
                yy += 40
            out.add(text(paras, ps.at(f.size), ax + pad, yy, aw - 2 * pad, f.height + 2, color="text", name="Aside"))
    return out


def two_column(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = header(ctx, out, s)
    cols = (s.get("columns") or [])[:3]
    k = max(1, len(cols))
    span = 12 // k
    hs = ctx.heading(ctx.sz["subheading"])
    bs = ctx.body(ctx.sz["body"])
    bottom = ctx.bottom
    heads = [paragraphs(c.get("title", "")) for c in cols]
    bodies = [paragraphs(c.get("bullets") if c.get("bullets") is not None else c.get("text", "")) for c in cols]
    _, w = ctx.col(0, span)
    hsz, hf = fit_group(heads, hs, w, hs.lh * ctx.sz["subheading"] * 2, ctx.sizes("subheading", "body"), max_lines=2)
    hh = max((f.height for f in hf), default=0)
    bsz, bf = fit_group(bodies, bs, w, bottom - top - hh - 30, ctx.sizes("body", "small"))
    for i, (c, f) in enumerate(zip(cols, bf)):
        out.check(f, f"column {i + 1}")
        x, w = ctx.col(i * span, span)
        out.add({"kind": "rect", "x": x, "y": top, "w": 32, "h": 3, "fill": "accent1", "name": "Rule"})
        out.add(text(heads[i], hs.at(hsz), x, top + 16, w, hh + 2, name=f"Column {i + 1} heading"))
        out.add(text(bodies[i], bs.at(bsz), x, top + 16 + hh + 10, w, f.height + 4, name=f"Column {i + 1} body"))
    return out


def text_image(ctx, s, n, variant=None):
    out = Out(ctx, n)
    variant = variant or "right"
    img = image(ctx, out, s.get("image"), "image")
    if not img:
        return bullets(ctx, {**s, "image": None}, n)
    out.info["variant"] = variant
    half = ctx.W / 2
    if variant == "right":
        out.add({"kind": "image", "data": img, "x": half + 12, "y": 0, "w": half - 12, "h": ctx.H, "name": "Image"})
        tx = ctx.m
    else:
        out.add({"kind": "image", "data": img, "x": 0, "y": 0, "w": half - 12, "h": ctx.H, "name": "Image"})
        tx = half + 12 + 24
    w = half - 12 - 24 - ctx.m
    sub = dict(s)
    top = _header_at(ctx, out, sub, tx, w)
    content = s.get("bullets") if s.get("bullets") is not None else s.get("body")
    _body_block(ctx, out, content, tx, top, w, ctx.bottom - top, "body")
    return out


def _header_at(ctx, out, s, x, w):
    """header() at another x: shift its elements."""
    tmp = Out(ctx, out.n)
    y = header(ctx, tmp, s, width=w)
    for e in tmp.el:
        e["x"] += x - ctx.m
    out.el.extend(tmp.el)
    out.warn.extend(tmp.warn)
    return y


def stats(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = header(ctx, out, s)
    items = (s.get("stats") or [])[:4]
    k = max(1, len(items))
    span = 12 // k if k > 1 else 6
    vs = ctx.heading(ctx.sz["display"])
    ls = ctx.body(ctx.sz["body"])
    _, w = ctx.col(0, span)
    values = [[{"runs": parse(str(it.get("value", ""))), "bullet": None}] for it in items]
    vsz, vf = fit_group(values, vs, w, vs.lh * ctx.sz["display"] * 1.05, ctx.sizes("display", "title", "heading", "subheading"), max_lines=1)
    labels = [paragraphs(it.get("label", "")) for it in items]
    bottom = ctx.bottom
    vh = vs.lh * vsz
    lsz, lf = fit_group(labels, ls, w, bottom - top - vh - 40, ctx.sizes("body", "small"))
    vcolor = ctx.on("background", "accent1", "text")
    block = 16 + vh + 6 + max((f.height for f in lf), default=0)
    if k > 1:
        top += max(0, (bottom - top - block) * 0.4)
    for i, it in enumerate(items):
        x, w = ctx.col(i * span, span)
        out.check(vf[i], f"stat {i + 1} value")
        out.check(lf[i], f"stat {i + 1} label")
        out.add({"kind": "line", "x1": x, "y1": top, "x2": x + w, "y2": top, "color": ctx.rule, "w_pt": 1, "name": "Rule"})
        out.add(text(values[i], vs.at(vsz), x, top + 16, w, vh + 2, color=vcolor, name=f"Stat {i + 1} value"))
        out.add(text(labels[i], ls.at(lsz), x, top + 16 + vh + 6, w, lf[i].height + 4, color="text2", name=f"Stat {i + 1} label"))
    if k == 1 and s.get("body"):
        x, w = ctx.col(7, 5)
        _body_block(ctx, out, s["body"], x, top + 16, w, bottom - top - 16, "body")
    return out


def _cards_variant(ctx, s, n, variant, top):
    """Lay out cards in a variant; returns (elements, fits, min size) without committing warnings."""
    out = Out(ctx, n)
    items = (s.get("items") or [])[:6]
    k = len(items)
    bottom = ctx.bottom
    has_icon = any(it.get("icon") for it in items)
    heads = [paragraphs(it.get("title", "")) for it in items]
    bodies = [paragraphs(it.get("text", "")) for it in items]
    hs, bs = ctx.heading(ctx.sz["subheading"]), ctx.body(ctx.sz["small"])
    if variant == "rows":
        gap = 14
        rh = (bottom - top - gap * (k - 1)) / k
        iw = min(28, rh * 0.8) if has_icon else 0
        x0 = ctx.m + (iw + 16 if has_icon else 0)
        hw = ctx.col(0, 3)[1]
        bw = ctx.W - ctx.m - (x0 + hw + 24)
        hs = ctx.heading(ctx.sz["body"])
        bsz, bf = fit_group(bodies, bs, bw, rh, ctx.sizes("body", "small", "caption"))
        hsz, hf = fit_group(heads, hs, hw, rh, [x for x in ctx.sizes("body", "small", "caption") if x <= max(bsz * 1.3, bsz + 2)] or [bsz], max_lines=2)
        for i, it in enumerate(items):
            y = top + i * (rh + gap)
            if i:
                out.add({"kind": "line", "x1": ctx.m, "y1": y - gap / 2, "x2": ctx.W - ctx.m, "y2": y - gap / 2, "color": ctx.rule, "w_pt": 1, "name": "Divider"})
            ic = icon(ctx, it.get("icon"), ctx.m, y + 2, iw) if has_icon else None
            if ic:
                out.add(ic)
            out.add(text(heads[i], hs.at(hsz), x0, y, hw, hf[i].height + 2, name=f"Item {i + 1} heading"))
            out.add(text(bodies[i], bs.at(bsz), x0 + hw + 24, y, bw, min(rh, bf[i].height + 4), color="text", name=f"Item {i + 1} text"))
        out.info["heading_lines"] = max((f.lines for f in hf), default=1)
        return out, hf + bf, min(hsz, bsz)
    per_row = k if variant == "columns" else (3 if k in (3, 5, 6) else 2)
    rows = math.ceil(k / per_row)
    gap = ctx.gut
    cw = (ctx.inner - gap * (per_row - 1)) / per_row
    pad = 18 if cw > 150 else 14
    ch_total = bottom - top
    chh = (ch_total - gap * (rows - 1)) / rows
    inner_w = cw - 2 * pad
    inline = rows > 1 and has_icon  # icon beside the heading saves a line of height
    ic_sz = 28 if chh > 150 else 22
    ic_block = ic_sz + 14 if has_icon and not inline else 0
    hw = inner_w - (ic_sz + 10 if inline else 0)
    # Heading and body sizes together: the largest body that fits, then the largest heading not below it.
    best = None
    for h_try in ctx.sizes("subheading", "body", "small"):
        hf = [fit(hp, hs, hw, hs.lh * h_try * 2 + 1, [h_try], max_lines=2) for hp in heads]
        if not all(f.fits for f in hf):
            continue
        hh = max((f.height for f in hf), default=0)
        if inline:
            hh = max(hh, ic_sz)
        avail = chh - 2 * pad - ic_block - hh - 8
        cap = ctx.readable(bs, inner_w)
        b_sizes = [b for b in ctx.sizes("body", "small", "caption") if b <= h_try and b <= cap] or [ctx.min]
        bsz, bf = fit_group(bodies, bs, inner_w, avail, b_sizes or [ctx.min])
        key = (all(f.fits for f in bf), bsz, h_try)
        if best is None or key > best[0]:
            best = (key, h_try, hf, hh, bsz, bf)
    if best is None:
        hsz, hf = fit_group(heads, hs, hw, hs.lh * ctx.sz["small"] * 2, [ctx.sz["small"]], max_lines=2)
        hh = max((f.height for f in hf), default=0)
        bsz, bf = fit_group(bodies, bs, inner_w, chh - 2 * pad - ic_block - hh - 8, ctx.sizes("small", "caption"))
    else:
        _, hsz, hf, hh, bsz, bf = best
    out.small(bsz, bodies, bs, inner_w, chh - 2 * pad - ic_block - hh - 8, "card text")
    out.info["heading_lines"] = max((f.lines for f in hf), default=1)
    need = 2 * pad + ic_block + hh + 8 + max((f.height for f in bf), default=0)
    card_h = min(chh, max(need, 120 if rows == 1 else 0))
    for i, it in enumerate(items):
        r, c = divmod(i, per_row)
        if variant == "grid" and r == rows - 1 and k % per_row:  # center a short last row
            off = (per_row - k % per_row) * (cw + gap) / 2
        else:
            off = 0
        x = ctx.m + off + c * (cw + gap)
        y = top + r * (card_h + gap)
        out.add({"kind": "rect", "x": x, "y": y, "w": cw, "h": card_h, "fill": "background2", "radius": ctx.radius, "name": f"Card {i + 1}"})
        yy = y + pad
        if has_icon:
            ic = icon(ctx, it.get("icon"), x + pad, yy, ic_sz)
            if ic:
                out.add(ic)
            yy += ic_block
        hx = x + pad + (ic_sz + 10 if inline else 0)
        out.add(text(heads[i], hs.at(hsz), hx, yy, hw, hh + 2, anchor="middle" if inline else "top", name=f"Card {i + 1} heading"))
        out.add(text(bodies[i], bs.at(bsz), x + pad, yy + hh + 8, inner_w, bf[i].height + 4, name=f"Card {i + 1} text"))
    return out, hf + bf, min(hsz, bsz)


def cards(ctx, s, n, variant=None):
    head = Out(ctx, n)
    top = header(ctx, head, s)
    k = len((s.get("items") or [])[:6])
    order = [variant] if variant else []
    order += ["columns", "grid", "rows"] if k <= 4 else ["grid", "rows"]
    order = [o for o in dict.fromkeys(order) if o in VARIANTS["cards"] and not (o == "columns" and k > 4)]
    # Best arrangement: everything fits, text at the theme's small size or larger, headings on one line,
    # then the larger text, then the earlier variant.
    tried = []
    for v in order:
        out, fits, m = _cards_variant(ctx, s, n, v, top)
        ok = all(f.fits for f in fits)
        one = out.info.get("heading_lines", 1) == 1
        key = (ok, m >= ctx.sz["small"] - 0.5, one, m, -order.index(v))
        tried.append((key, v, out, fits))
        if ok and one and m >= ctx.sz["small"] - 0.5:
            break
    _, v, out, fits = max(tried, key=lambda t: t[0])
    out.el[:0] = head.el
    out.warn[:0] = head.warn
    for i, f in enumerate(fits):
        out.check(f, f"card {i % max(k, 1) + 1} {'heading' if i < k else 'text'}")
    out.info["variant"] = v
    return out


def process(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = header(ctx, out, s)
    steps = (s.get("steps") or [])[:6]
    k = max(1, len(steps))
    bottom = ctx.bottom
    gap = ctx.gut
    cw = (ctx.inner - gap * (k - 1)) / k
    d = 30
    hs, bs = ctx.heading(ctx.sz["body"]), ctx.body(ctx.sz["small"])
    heads = [paragraphs(st.get("title", "")) for st in steps]
    bodies = [paragraphs(st.get("text", "")) for st in steps]
    cap = ctx.readable(bs, cw - 4)
    best = None
    for h_try in ctx.sizes("subheading", "body", "small"):
        hf = [fit(hp, hs, cw - 4, hs.lh * h_try * 2 + 1, [h_try], max_lines=2) for hp in heads]
        if not all(f.fits for f in hf):
            continue
        hh = max((f.height for f in hf), default=0)
        b_sizes = [b for b in ctx.sizes("body", "small", "caption") if b <= h_try and b <= cap] or [ctx.min]
        bsz, bf = fit_group(bodies, bs, cw - 4, bottom - top - d - 18 - hh - 8, b_sizes)
        one = max((f.lines for f in hf), default=1) == 1
        key = (all(f.fits for f in bf), one, bsz, h_try)
        if best is None or key > best[0]:
            best = (key, h_try, hf, hh, bsz, bf)
    if best is None:
        hsz, hf = fit_group(heads, hs, cw - 4, hs.lh * ctx.sz["small"] * 2, [ctx.sz["small"]], max_lines=2)
        hh = max((f.height for f in hf), default=0)
        bsz, bf = fit_group(bodies, bs, cw - 4, bottom - top - d - 18 - hh - 8, ctx.sizes("small", "caption"))
    else:
        _, hsz, hf, hh, bsz, bf = best
    block = d + 18 + hh + 8 + max((f.height for f in bf), default=0)
    top += max(0, (bottom - top - block) * 0.25)
    numc = ctx.on("accent1", "background", "text")
    out.add({"kind": "line", "x1": ctx.m + d / 2, "y1": top + d / 2, "x2": ctx.m + (k - 1) * (cw + gap) + d / 2, "y2": top + d / 2,
             "color": ctx.rule, "w_pt": 1.5, "name": "Connector"})
    ns = ctx.heading(13, T._available_weight(ctx.theme["fonts"]["heading"]["family"], 700))
    ns.lh = 1.2
    for i, st in enumerate(steps):
        x = ctx.m + i * (cw + gap)
        out.add({"kind": "rect", "shape": "ellipse", "x": x, "y": top, "w": d, "h": d, "fill": "accent1", "name": f"Step {i + 1} marker"})
        out.add(text([{"runs": [(str(i + 1), {})], "bullet": None}], ns, x, top, d, d, color=numc, align="center", anchor="middle", name=f"Step {i + 1} number"))
        out.add(text(heads[i], hs.at(hsz), x, top + d + 18, cw - 4, hh + 2, name=f"Step {i + 1} heading"))
        out.check(hf[i], f"step {i + 1} heading")
        out.check(bf[i], f"step {i + 1} text")
        out.add(text(bodies[i], bs.at(bsz), x, top + d + 18 + hh + 8, cw - 4, bf[i].height + 4, color="text", name=f"Step {i + 1} text"))
    return out


def comparison(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = header(ctx, out, s)
    cols = (s.get("columns") or [])[:3]
    k = max(1, len(cols))
    gap = ctx.gut
    cw = (ctx.inner - gap * (k - 1)) / k
    pad = 18
    bottom = ctx.bottom
    hs, bs = ctx.heading(ctx.sz["subheading"]), ctx.body(ctx.sz["small"])
    heads = [paragraphs(c.get("title", "")) for c in cols]
    bodies = [paragraphs(c.get("points") or c.get("bullets") or c.get("text") or []) for c in cols]
    hsz, hf = fit_group(heads, hs, cw - 2 * pad, hs.lh * ctx.sz["subheading"] * 2, ctx.sizes("subheading", "body"), max_lines=2)
    hh = max((f.height for f in hf), default=0)
    bsz, bf = fit_group(bodies, bs, cw - 2 * pad, bottom - top - 2 * pad - hh - 14, ctx.sizes("body", "small", "caption"))
    ph = min(bottom - top, 2 * pad + hh + 14 + max((f.height for f in bf), default=0) + 4)
    for i, c in enumerate(cols):
        x = ctx.m + i * (cw + gap)
        hi = bool(c.get("highlight"))
        fill = "text2" if hi else "background2"
        fg = "background" if hi else "text"
        out.add({"kind": "rect", "x": x, "y": top, "w": cw, "h": ph, "fill": fill, "radius": ctx.radius, "name": f"Column {i + 1}"})
        out.add(text(heads[i], hs.at(hsz), x + pad, top + pad, cw - 2 * pad, hh + 2, color=fg, name=f"Column {i + 1} heading"))
        out.check(bf[i], f"column {i + 1}")
        out.add(text(bodies[i], bs.at(bsz), x + pad, top + pad + hh + 14, cw - 2 * pad, bf[i].height + 4, color=fg,
                     bullet_color=ctx.on(fill, "accent1", "background2" if hi else "text2"), name=f"Column {i + 1} points"))
    return out


def quote(ctx, s, n, variant=None):
    out = Out(ctx, n)
    x, w = ctx.col(1, 10)
    hs = ctx.heading(ctx.sz["title"])
    qp = paragraphs(s.get("quote", ""))
    f = out.check(fit(qp, hs, w, 200, ctx.sizes("title", "heading", "subheading"), max_lines=5), "quote")
    by = [{"runs": [(s.get("by", ""), {"bold": True})], "bullet": None}] if s.get("by") else []
    if s.get("role"):
        by.append({"runs": parse(s["role"]), "bullet": None})
    bs = ctx.body(ctx.sz["body"])
    bh = measure(by, bs, w)[0] if by else 0
    block = 60 + f.height + (24 + bh if by else 0)
    y = (ctx.H - block) / 2
    ms = ctx.heading(96)
    ms.lh = 1.0
    out.add(text([{"runs": [("“", {})], "bullet": None}], ms, x - 4, y - 10, 80, 80, color=ctx.on("background", "accent1", "text2"), name="Quote mark", decor=True))
    y += 60
    out.add(text(qp, hs.at(f.size), x, y, w, f.height + 2, name="Quote"))
    y += f.height + 24
    if by:
        out.add(text(by, bs, x, y, w, bh + 2, color="text2", name="Attribution"))
    return out


def agenda(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = header(ctx, out, s)
    items = (s.get("agenda") or s.get("items") or [])[:8]
    k = len(items)
    two = k > 4
    per = math.ceil(k / 2) if two else k
    span = 6 if two else 9
    bottom = ctx.bottom
    rh = min((bottom - top) / max(per, 1), ctx.sz["subheading"] * 2.6)
    hs = ctx.heading(ctx.sz["subheading"])
    ns = ctx.heading(ctx.sz["subheading"])
    texts = [paragraphs(it if isinstance(it, str) else it.get("title", "")) for it in items]
    _, w = ctx.col(0, span)
    tsz, tf_ = fit_group(texts, hs, w - 56, rh - 6, ctx.sizes("subheading", "body", "small"), max_lines=2)
    numc = ctx.on("background", "accent1", "text2")
    for i, t in enumerate(texts):
        c, r = divmod(i, per)
        x, w = ctx.col(c * 6, span)
        y = top + r * rh
        out.add({"kind": "line", "x1": x, "y1": y, "x2": x + w, "y2": y, "color": ctx.rule, "w_pt": 1, "name": "Divider"})
        out.add(text([{"runs": [(f"{i + 1:02d}", {})], "bullet": None}], ns.at(tsz), x, y + 10, 48, tsz * ns.lh + 2, color=numc, name=f"Item {i + 1} number"))
        out.add(text(t, hs.at(tsz), x + 56, y + 10, w - 56, tf_[i].height + 2, name=f"Item {i + 1}"))
        out.check(tf_[i], f"agenda item {i + 1}")
    return out


def chart(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = header(ctx, out, s)
    ch = s.get("chart") or {}
    data = [d for d in (ch.get("data") or []) if isinstance(d.get("value"), (int, float))][:12]
    bottom = ctx.bottom
    has_side = bool(s.get("takeaway") or s.get("body"))
    x, w = ctx.col(0, 8 if has_side else 12)
    if has_side:
        w -= 16
    if data:
        k = len(data)
        hi = ch.get("highlight")
        if hi is None:
            hi = max(range(k), key=lambda i: data[i]["value"])
        unit = ch.get("unit", "") or ""
        # A short unit (%, x, pt, " k") rides on each value; a longer one ("installs, Nov 12 to Dec 9") is said
        # once, above the plot, not repeated on every bar.
        axis_unit = unit.strip() if len(unit.strip()) > 3 else ""
        if axis_unit:
            unit = ""
            us = ctx.body(ctx.sz["caption"])
            out.add(text(paragraphs(axis_unit[0].upper() + axis_unit[1:]), us, x, top, w, us.size * us.lh + 2, color="text2", name="Unit"))
            top += us.size * us.lh + 8
        vmax = max(d["value"] for d in data) or 1
        ls = ctx.body(ctx.sz["caption"])
        vs = ctx.heading(ctx.sz["small"], T._available_weight(ctx.theme["fonts"]["heading"]["family"], 700))
        vs.lh = 1.2
        label_h = ls.size * ls.lh * 2 + 6
        val_h = vs.size * vs.lh + 6
        plot_top, plot_bottom = top + val_h, bottom - label_h
        gap = max(8, min(24, w / k * 0.28))
        bw = min((w - gap * (k - 1)) / k, 96)
        x += (w - (bw * k + gap * (k - 1))) / 2  # few bars: keep them slim and centered
        labels = [paragraphs(str(d.get("label", ""))) for d in data]
        lsz, lf = fit_group(labels, ls, bw + gap - 2, label_h, ctx.sizes("caption", "small", floor=ctx.min), max_lines=2)
        for i, d in enumerate(data):
            bh = max(2, (plot_bottom - plot_top) * d["value"] / vmax)
            bx = x + i * (bw + gap)
            by = plot_bottom - bh
            fill = "accent1" if i == hi else ctx.rule
            out.add({"kind": "rect", "x": bx, "y": by, "w": bw, "h": bh, "fill": fill, "radius": min(ctx.radius / 2, bw / 4), "name": f"Bar {i + 1}"})
            val = f"{d['value']:,}".rstrip("0").rstrip(".") if isinstance(d["value"], float) else f"{d['value']:,}"
            out.add(text([{"runs": [(val + unit, {})], "bullet": None}], vs, bx - gap / 2, by - val_h, bw + gap, val_h, color="text" if i == hi else "text2",
                         align="center", anchor="bottom", name=f"Bar {i + 1} value"))
            out.add(text(labels[i], ls.at(lsz), bx - gap / 2 + 1, plot_bottom + 6, bw + gap - 2, label_h, color="text2", align="center", name=f"Bar {i + 1} label"))
        span = bw * k + gap * (k - 1)
        out.add({"kind": "line", "x1": x - gap / 2, "y1": plot_bottom, "x2": x + span + gap / 2, "y2": plot_bottom, "color": ctx.rule, "w_pt": 1, "name": "Baseline"})
    else:
        out.warn.append(f"slide {n}, chart: no numeric data.")
    if has_side:
        sx, sw = ctx.col(8, 4)
        sx, sw = sx + 8, sw - 8
        y = top
        if s.get("takeaway"):
            # body size: a takeaway points at the chart, it doesn't shout over the title (unslop undue_scale)
            hs = ctx.heading(ctx.sz["body"])
            tp = paragraphs(s["takeaway"])
            f = out.check(fit(tp, hs, sw, (bottom - top) * 0.6, ctx.sizes("body", "small")), "takeaway")
            out.add({"kind": "rect", "x": sx, "y": y, "w": 32, "h": 3, "fill": "accent1", "name": "Rule"})
            out.add(text(tp, hs.at(f.size), sx, y + 14, sw, f.height + 2, name="Takeaway"))
            y += 14 + f.height + 12
        if s.get("body"):
            _body_block(ctx, out, s["body"], sx, y, sw, bottom - y, "body", sizes=ctx.sizes("small", "caption"), color="text2")
    return out


def closing(ctx, s, n, variant=None):
    out = Out(ctx, n)
    ebg, efg = ctx.emphasis()
    out.info["background"] = ebg
    x, w = ctx.col(0, 10)
    hs = ctx.heading(ctx.sz["display"])
    tp = paragraphs(s.get("title", ""))
    ft = out.check(fit(tp, hs, w, hs.lh * ctx.sz["display"] * 3, ctx.sizes("display", "title", "heading"), max_lines=3), "title")
    sub = paragraphs(s.get("subtitle") or s.get("lead") or "")
    bs = ctx.body(ctx.sz["subheading"])
    fs = fit(sub, bs, w, bs.lh * bs.size * 3, ctx.sizes("subheading", "body"), max_lines=3) if sub else None
    cta = s.get("cta") or s.get("contact")
    cs = ctx.heading(ctx.sz["subheading"], T._available_weight(ctx.theme["fonts"]["heading"]["family"], 600))
    block = ft.height + (16 + fs.height if fs else 0) + (36 + cs.size * cs.lh if cta else 0)
    y = (ctx.H - block) / 2
    out.add(text(tp, hs.at(ft.size), x, y, w, ft.height + 2, color=efg, placeholder="title", name="Title"))
    y += ft.height + 16
    if fs:
        out.add(text(sub, bs.at(fs.size), x, y, w, fs.height + 2, color=ctx.on(ebg, "background2", efg, need=4.5), name="Subtitle"))
        y += fs.height + 36
    if cta:
        out.add(text(paragraphs(cta), cs, x, y, w, cs.size * cs.lh + 2, color=ctx.on(ebg, "accent1", "background2", efg, need=4.5), name="Call to action"))
    return out


def footer(ctx, s, n):
    """Sources and caveats under the content, at caption size: (elements, height reserved)."""
    lines = []
    if s.get("footnote"):
        lines.append(str(s["footnote"]))
    if s.get("source"):
        src = s["source"]
        lines.append("Source: " + ("; ".join(src) if isinstance(src, list) else str(src)))
    if not lines:
        return [], 0, []
    fs = ctx.body(max(ctx.min, ctx.sz["caption"]))
    fs.lh = 1.3
    fs.space = 0.2
    paras = [{"runs": parse(l), "bullet": None} for l in lines]
    w = ctx.inner
    f = fit(paras, fs, w, fs.lh * fs.size * 3 + 2, [fs.size], max_lines=3)
    out = Out(ctx, n)
    out.check(f, "sources and notes")
    h = f.height
    # Hang from the rule under the type area, in the bottom margin; take room from the content only if
    # the notes are deeper than the margin.
    top = ctx.area_bottom + ctx.grid.unit * 2
    room = ctx.H - 10 - top
    reserve = max(0, h - room)
    y = top - reserve
    return [text(paras, fs, ctx.m, y, w, h + 2, color="text2", name="Sources")], reserve, out.warn


def table(ctx, s, n, variant=None):
    """A native table: header row, cells fitted with one size, columns sized to their content."""
    out = Out(ctx, n)
    top = header(ctx, out, s)
    tb = s.get("table") or {}
    cols = [str(c) for c in (tb.get("columns") or [])]
    rows = [[("" if v is None else str(v)) for v in r] for r in (tb.get("rows") or [])][:14]
    if len(tb.get("rows") or []) > 14:
        out.warn.append(f"slide {n}, table: {len(tb['rows'])} rows; 14 fit on a slide. Split it or move the full table to an appendix.")
    k = max([len(cols)] + [len(r) for r in rows] + [1])
    cols += [""] * (k - len(cols))
    rows = [r + [""] * (k - len(r)) for r in rows]
    bottom = ctx.bottom
    x, w = ctx.m, ctx.inner
    pad_x, pad_y = 8, 5
    hs = ctx.heading(ctx.sz["small"], T._available_weight(ctx.theme["fonts"]["heading"]["family"], max(600, ctx.theme["fonts"]["heading"].get("weight", 400))))
    bs = ctx.body(ctx.sz["small"])
    bs.lh = min(bs.lh, 1.3)
    hs.lh = 1.25
    numeric = [all(_is_num(r[j]) for r in rows if r[j]) and any(r[j] for r in rows) for j in range(k)]
    best = None
    for size in ctx.sizes("body", "small", "caption"):
        b, h = bs.at(size), hs.at(size)
        need = [max([text_width(cols[j], h)] + [text_width(r[j], b) for r in rows]) + 2 * pad_x + 2 for j in range(k)]
        widths = _share(need, w)
        heights = []
        ok = True
        for ri, r in enumerate([cols] + rows):
            st = h if ri == 0 else b
            lines = [measure([{"runs": parse(c), "bullet": None}], st, widths[j] - 2 * pad_x)[1] for j, c in enumerate(r)]
            heights.append(max(lines) * st.lh * st.size + 2 * pad_y)
        total = sum(heights)
        ok = total <= bottom - top
        best = (size, widths, heights) if (best is None or ok) else best
        if ok:
            break
    size, widths, heights = best
    if sum(heights) > bottom - top:
        out.warn.append(f"slide {n}, table: {len(rows)} rows don't fit at {size:g} pt. Cut rows or columns, or split the table.")
    out.add({"kind": "table", "x": x, "y": top, "w": w, "col_widths": widths, "row_heights": heights,
             "cells": [cols] + rows, "header_style": hs.at(size), "body_style": bs.at(size), "pad": (pad_x, pad_y),
             "align": ["right" if numeric[j] else "left" for j in range(k)], "rule": ctx.rule, "name": "Table"})
    return out


def _is_num(v):
    import re as _re
    return bool(_re.fullmatch(r"[\s$€£¥+\-−]*[\d.,]+\s*(%|[kKmMbB]|pt|x|×|days?|hrs?|h|ms|s)?\s*", v or ""))


def _share(need, total):
    """Column widths: what each needs, scaled to fill the width; wide columns give way first."""
    s = sum(need)
    if s <= total:
        extra = total - s
        return [n + extra * n / s for n in need]
    cap = total / len(need)
    small = [n for n in need if n <= cap]
    big = [n for n in need if n > cap]
    left = total - sum(small)
    bs = sum(big) or 1
    return [n if n <= cap else left * n / bs for n in need]


LAYOUTS = {"cover": cover, "section": section, "statement": statement, "bullets": bullets, "two_column": two_column,
           "text_image": text_image, "stats": stats, "cards": cards, "process": process, "comparison": comparison,
           "quote": quote, "agenda": agenda, "chart": chart, "closing": closing, "table": table}


def _library():
    from . import library
    return library.LAYOUTS
PPTX_LAYOUT = {"cover": "Cover", "section": "Section", "closing": "Section", "quote": "Blank"}


def choose(s, i, n):
    """The layout for a slide: as given, or from the shape of its content."""
    if s.get("layout") in LAYOUTS:
        return s["layout"]
    if i == 0:
        return "cover"
    # library layouts, by their distinctive fields
    for key, lay in (("findings", "exec_summary"), ("question", "key_question"), ("situation", "scr"), ("row_labels", "segment_matrix"),
                     ("criteria", "options_matrix"), ("groups", "results_focus"), ("people", "people"), ("sidebar", "exhibit_sidebar")):
        if s.get(key):
            return lay
    if s.get("left") and s.get("right"):
        return "dilemma"
    if s.get("values") and s.get("rows") and s.get("columns"):
        return "heatmap"
    if s.get("rows") and any(isinstance(r, dict) and r.get("series") for r in s["rows"]):
        return "sparkline_rows"
    if s.get("rows") and any(isinstance(r, dict) and r.get("values") for r in s["rows"]):
        return "table_bars"
    if s.get("steps") and all(isinstance(x, str) for x in s["steps"]):
        return "next_steps"
    if s.get("items") and all(isinstance(x, dict) and x.get("label") for x in s["items"]):
        return "feature_trio"
    for key, lay in (("quote", "quote"), ("stats", "stats"), ("steps", "process"), ("chart", "chart"), ("table", "table"),
                     ("agenda", "agenda"), ("statement", "statement")):
        if s.get(key):
            return lay
    if s.get("columns"):
        return "comparison" if any(c.get("points") or c.get("highlight") for c in s["columns"]) else "two_column"
    if s.get("items"):
        return "cards"
    if s.get("image") and (s.get("body") or s.get("bullets")):
        return "text_image"
    if i == n - 1 and (s.get("cta") or s.get("contact")):
        return "closing"
    if s.get("section") or s.get("number") is not None:
        return "section"
    if s.get("bullets") or s.get("body"):
        return "bullets"
    return "statement"
