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
    report = {"title_size": tsize, "slides": [], "warnings": [], "notes": [], "info": []}
    tells = []
    prev = None
    heavy = 0
    last_tracker = None
    label_hits = {}  # slide → labels drawn above its title (trackers, eyebrows)
    shows = set()  # grid parts to write as Slides guides (deck-wide)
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
        # A tracker says where a section starts: shown on the first slide of each section, as typed.
        tr = s.get("tracker") if kind not in ("cover", "section", "closing") else None
        if tr and tr != last_tracker:
            out.el.extend(LIB.tracker(ctx, tr, out.el))
        if kind in ("cover", "section"):
            last_tracker = None
        elif tr:
            last_tracker = tr
        # The grid: Slides guides, deck-wide (Slides has no per-slide guides). {"as": "shapes"} on the deck or a
        # slide draws it as a group of thin shapes instead, for a slide that should show its grid when presented.
        gs = s.get("grid", spec.get("grid"))
        if gs:
            show = tuple((gs.get("show") if isinstance(gs, dict) else None) or ("margins", "columns", "rows"))
            if isinstance(gs, dict) and gs.get("as") == "shapes":
                out.el.append(ctx.grid.element(show))
            else:
                shows |= set(show)
        has_title = any(e.get("placeholder") == "title" for e in out.el)
        lay = L.PPTX_LAYOUT.get(kind) or ("Title Only" if has_title else "Blank")
        if lay == "Cover" and not has_title:
            lay = "Blank"
        label_hits[i + 1] = U.labels_above_title(out.el)
        found = U.check_elements(i + 1, [e for e in out.el if e.get("kind") != "grid"], W, H, kind=kind)
        tells += found
        out.warn += [f["detail"] + " Cut copy or split the slide." for f in found if f["severity"] == "warn"]
        # Every text element becomes a placeholder on a layout made for this slide, so it follows the master.
        layout = deck.text_layout(pptx_layouts[lay], kind, out.el)
        slide = deck.new_slide(layout, background=out.info.get("background"))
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
    tells += U.check_labels(label_hits, [i + 1 for i, k in enumerate(kinds) if k not in U.FRAME])
    report["unslop"] = U.merge(tells)
    if shows:
        deck.set_guides(*ctx.grid.guides(tuple(sorted(shows))))
        report["info"].append(f"Grid ({ctx.grid.name}) written as Slides guides, deck-wide: View > Guides > Show guides.")
    t = deck.ties
    report["fonts"] = {"tied_runs": t["tied"], "pinned_runs": t["pinned"], "pinned_fonts": sorted(t["why"])}
    report["info"].append(f"Fonts: {t['tied']} text runs take their font from the master (Slides: Theme builder or "
                          "Slide > Edit theme), so a theme font change reaches them. Bullet dots keep their font (Slides sets it on import).")
    if t["pinned"]:
        report["info"].append(
            f"{t['pinned']} of {t['tied'] + t['pinned']} text runs keep their own font ({', '.join(sorted(t['why']))}), "
            "so a theme font change won't reach them: a heading font on text other than the title, or a weight "
            "Slides only knows by name. Table text is always set per cell.")
    return deck.save(), report
