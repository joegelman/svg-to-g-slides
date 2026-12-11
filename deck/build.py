"""Deck spec + theme → .pptx bytes and a report.

    from deck.build import build
    pptx, report = build(spec, theme, icon=lambda name, hex: svg_or_None, image=lambda src: bytes_or_None)

spec = {"title": "...", "slides": [ {...}, ... ]}; each slide is content, with an optional "layout"
(see layouts.LAYOUT_NAMES) and "notes". Without a layout, the shape of the content decides: items → cards,
stats → stats, steps → process, quote → quote, columns → two_column / comparison, chart → chart,
image + body → text_image, the first slide → cover, a last slide with cta → closing.
"""
from . import layouts as L
from . import library as LIB
from . import unslop as U

L.LAYOUTS.update(LIB.LAYOUTS)
L.LAYOUT_NAMES += [k for k in LIB.LAYOUTS if k not in L.LAYOUT_NAMES]
from .fit import fit, paragraphs
from .pptx_out import Deck

TEXT_HEAVY = {"bullets", "two_column"}
MAX_SLIDES = 40


def title_size(ctx_sizes, deck, slides, kinds, width):
    """One title size for the deck: the largest step at which every content title fits on two lines."""
    hs = deck.style("heading")
    steps = [ctx_sizes[k] for k in ("title", "heading", "subheading") if k in ctx_sizes]
    titles = [paragraphs(s.get("title", "")) for s, k in zip(slides, kinds)
              if s.get("title") and k not in ("cover", "section", "closing", "statement", "quote")]
    for size in sorted(set(steps), reverse=True):
        if all(fit(t, hs, width, hs.lh * size * 2 + 1, [size], max_lines=2).fits for t in titles):
            return size
    return min(steps)


def build(spec, theme, icon=None, image=None):
    slides = [s for s in (spec.get("slides") or []) if isinstance(s, dict)][:MAX_SLIDES]
    if not slides:
        raise ValueError("The deck has no slides.")
    deck = Deck(theme)
    n = len(slides)
    kinds = [L.choose(s, i, n) for i, s in enumerate(slides)]
    g = theme["grid"]
    inner = g["width"] - 2 * g["margin"]
    sizes = theme["type"]["sizes"]
    tsize = title_size(sizes, deck, slides, kinds, inner)
    ctx = L.Ctx(deck, theme, tsize, icon=icon, image=image)
    hs = deck.style("heading")
    m, W, H = g["margin"], g["width"], g["height"]
    th = hs.lh * tsize * 2
    dh = hs.lh * sizes["display"] * 2
    half = (inner - g["gutter"] * 2) / 2
    geometry = {
        "title": (m, 30, inner, th), "body": (m, 30 + th + 24, inner, H - m - (30 + th + 24)),
        "cover_title": (m, H / 2 - dh + 20, ctx.col(0, 10)[1], dh), "cover_sub": (m, H / 2 + 34, ctx.col(0, 10)[1], 70),
        "section_title": (m, H - m - 70 - dh, ctx.col(0, 10)[1], dh), "section_sub": (m, H - m - 56, ctx.col(0, 10)[1], 44),
        "col1": (m, 30 + th + 24, half, H - m - (30 + th + 24)),
        "col2": (m + half + g["gutter"] * 2, 30 + th + 24, half, H - m - (30 + th + 24)),
    }
    deck.emphasis = ctx.emphasis()
    pptx_layouts = deck.build_master(tsize, geometry)
    report = {"title_size": tsize, "slides": [], "warnings": [], "notes": []}
    tells = []
    prev = None
    heavy = 0
    for i, (s, kind) in enumerate(zip(slides, kinds)):
        variant = s.get("variant")
        # Variation: alternate the image side; don't repeat the previous card arrangement if another fits.
        if not variant and prev and prev[0] == kind:
            if kind == "text_image":
                variant = "left" if prev[1] == "right" else "right"
            elif kind == "cards":
                variant = {"columns": "rows", "rows": "columns", "grid": "rows"}.get(prev[1])
        foot, foot_h, foot_warn = L.footer(ctx, s, i + 1) if kind not in ("cover", "section", "closing") else ([], 0, [])
        ctx.bottom = ctx.area_bottom - foot_h
        try:
            out = L.LAYOUTS[kind](ctx, s, i + 1, variant)
        except Exception as e:  # noqa: BLE001 - one bad slide shouldn't sink the deck
            out = L.Out(ctx, i + 1)
            out.warn.append(f"slide {i + 1}: couldn't lay out as {kind} ({e}); left blank.")
        ctx.bottom = ctx.area_bottom
        out.el.extend(foot)
        out.warn.extend(foot_warn)
        if s.get("tracker") and kind not in ("cover", "section", "closing"):
            out.el.extend(LIB.tracker(ctx, s["tracker"], out.el))
        # The grid, as an element: deck-wide (spec "grid") or per slide ("grid" on the slide wins).
        gs = s.get("grid", spec.get("grid"))
        if gs:
            show = gs.get("show") if isinstance(gs, dict) else None
            out.el.append(ctx.grid.element(tuple(show or ("margins", "columns", "rows"))))
        has_title = any(e.get("placeholder") == "title" for e in out.el)
        lay = L.PPTX_LAYOUT.get(kind) or ("Title Only" if has_title else "Blank")
        if lay == "Cover" and not has_title:
            lay = "Blank"
        found = U.check_elements(i + 1, [e for e in out.el if e.get("kind") != "grid"], W, H)
        tells += found
        out.warn += [f["detail"] + " Cut copy or split the slide." for f in found if f["severity"] == "warn"]
        slide = deck.new_slide(pptx_layouts[lay], background=out.info.get("background"))
        deck.render(slide, out.el, notes=s.get("notes"))
        v = out.info.get("variant")
        heavy = heavy + 1 if kind in TEXT_HEAVY else 0
        if heavy == 3:
            out.warn.append(f"slide {i + 1}: third text-heavy slide in a row; consider cards, stats or an image.")
        report["slides"].append({"n": i + 1, "layout": kind, **({"variant": v} if v else {}), "warnings": out.warn})
        report["warnings"] += out.warn
        report["notes"] += out.notes
        prev = (kind, v)
    tells += U.check_spec(slides, kinds)
    report["unslop"] = U.merge(tells)
    return deck.save(), report
