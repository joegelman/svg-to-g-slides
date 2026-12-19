"""Layout library: slide structures inferred from consulting and pitch decks, placed on the grid
(deck/grid.py). Each layout is a function (ctx, slide, n, variant) → Out, like layouts.py, and an entry
in CATALOG that says when to use it and which fields it reads. Planned entries are documented patterns
not built yet.

Structures only: no brand, palette or wording from the source decks. Colors come from the theme, type
from its scale, positions from its grid. Rules from the grid module apply: text hangs from rules
(2 pt between major parts, 1 pt between items), flush left, few sizes per slide.
"""
from . import color as C
from . import theme as T
from .fit import fit, fit_group, measure, paragraphs, parse, text_width
from .layouts import Out, _mix, header, icon, image, text

# ---------------------------------------------------------------- catalog

CORE = [  # the general layouts in layouts.py
    {"id": "cover", "family": "core", "status": "built", "use": "First slide.", "fields": {"title": "str", "subtitle": "str?", "meta": "str?", "image": "str?"}},
    {"id": "section", "family": "core", "status": "built", "use": "Section divider.", "fields": {"number": "int?", "title": "str", "subtitle": "str?"}},
    {"id": "statement", "family": "core", "status": "built", "use": "One sentence, large.", "fields": {"statement": "str", "support": "str?"}},
    {"id": "bullets", "family": "core", "status": "built", "use": "Title and text or bullets, with an optional aside.", "fields": {"title": "str", "body | bullets": "str | [str]", "aside": "str?"}},
    {"id": "two_column", "family": "core", "status": "built", "use": "Two columns of text.", "fields": {"title": "str", "columns": "[{title, text | bullets}] (2)"}},
    {"id": "text_image", "family": "core", "status": "built", "use": "Text beside a full-height picture.", "fields": {"title": "str", "body": "str | [str]", "image": "str"}},
    {"id": "stats", "family": "core", "status": "built", "use": "One to four numbers with labels.", "fields": {"title": "str", "stats": "[{value, label}]"}},
    {"id": "cards", "family": "core", "status": "built", "use": "Two to six cards with icons.", "fields": {"title": "str", "items": "[{icon?, title, text}]"}},
    {"id": "process", "family": "core", "status": "built", "use": "Steps in order.", "fields": {"title": "str", "steps": "[{title, text}]"}},
    {"id": "comparison", "family": "core", "status": "built", "use": "Columns of points, one highlighted.", "fields": {"title": "str", "columns": "[{title, points, highlight?}]"}},
    {"id": "quote", "family": "core", "status": "built", "use": "A quote with attribution.", "fields": {"quote": "str", "by": "str?", "role": "str?"}},
    {"id": "agenda", "family": "core", "status": "built", "use": "Agenda list.", "fields": {"title": "str?", "agenda": "[str]"}},
    {"id": "chart", "family": "core", "status": "built", "use": "Bar chart with its takeaway.", "fields": {"title": "str", "chart": "{data: [{label, value}], unit?, highlight?}", "takeaway": "str?"}},
    {"id": "table", "family": "core", "status": "built", "use": "A table, numbers right-aligned.", "fields": {"title": "str", "table": "{columns, rows}"}},
    {"id": "closing", "family": "core", "status": "built", "use": "Last slide.", "fields": {"title": "str", "cta": "str?"}},
]

CATALOG = [
    # consulting
    {"id": "exec_summary", "family": "consulting", "status": "built",
     "use": "Executive summary: 2-5 findings, each a marker, a one-sentence finding in bold and a few supporting points.",
     "fields": {"title": "str", "lead": "str?", "findings": "[{marker?, headline, points: [str]}]"}},
    {"id": "key_question", "family": "consulting", "status": "built",
     "use": "Frame the question the deck answers: what's being debated on the left, the core question large on the right.",
     "fields": {"title": "str?", "context": "[{title, text}] (2-4)", "question": "str"}},
    {"id": "exhibit_sidebar", "family": "consulting", "status": "built",
     "use": "One exhibit (bar chart, table, stats, bullets or image) with a full-height panel of key results beside it.",
     "fields": {"title": "str", "exhibit": "{chart | table | stats | bullets | image}", "sidebar_title": "str?",
                "sidebar": "[str]", "sidebar_style": "dark | light"}},
    {"id": "options_matrix", "family": "consulting", "status": "built",
     "use": "Compare 2-4 options on the same criteria: options across, criteria down, a short text in each cell.",
     "fields": {"title": "str", "options": "[{title, icon?, subtitle?}]", "criteria": "[str]",
                "cells": "[[str per option] per criterion]", "footer": "[str per option]?"}},
    {"id": "heatmap", "family": "consulting", "status": "built",
     "use": "A value for every combination of two dimensions (scenario × strategy), colored by sign and size, with a legend.",
     "fields": {"title": "str", "rows": "[str]", "columns": "[str]", "values": "[[number | str]]", "unit": "str?",
                "thresholds": "[number]? (e.g. [-15, 0, 15])", "column_groups": "[{title, span}]?", "takeaways": "[str]?"}},
    {"id": "table_bars", "family": "consulting", "status": "built",
     "use": "A profile table of entities with a small bar (or two, now vs later) at the end of each row.",
     "fields": {"title": "str", "columns": "[str]", "rows": "[{label, cells: [str], values: [number] (1-2)}]",
                "bar_title": "str?", "series": "[str]? (names of the 1-2 values)", "unit": "str?"}},
    {"id": "segment_matrix", "family": "consulting", "status": "built",
     "use": "Segments on two axes (age × spending, size × region): a labeled grid of cells, each with a few facts and a badge; highlight the ones that matter.",
     "fields": {"title": "str", "row_labels": "[str]", "column_labels": "[str]",
                "cells": "[[{title, lines: [str], badge?, highlight?}]]"}},
    {"id": "sparkline_rows", "family": "consulting", "status": "built",
     "use": "Small multiples: one row per region or segment, with its label, two or three points and a line on a shared scale.",
     "fields": {"title": "str", "rows": "[{label, icon?, points: [str], series: [number]}]", "x_labels": "[str]?", "unit": "str?"}},
    # pitch
    {"id": "scr", "family": "pitch", "status": "built",
     "use": "Situation, complication, resolution on one slide: the whole pitch in three labeled paragraphs.",
     "fields": {"title": "str?", "situation": "str", "complication": "str", "resolution": "str"}},
    {"id": "dilemma", "family": "pitch", "status": "built",
     "use": "Two sides of a tension, each a label, one big number and a caption (growth driver vs cost center).",
     "fields": {"title": "str", "lead": "str?", "left": "{label, value, caption}", "right": "{label, value, caption}"}},
    {"id": "feature_trio", "family": "pitch", "status": "built",
     "use": "What you get: 2-4 columns, each a category label, a one-line claim and a screenshot or icon.",
     "fields": {"title": "str", "items": "[{label, title, text?, image? | icon?}]"}},
    {"id": "results_focus", "family": "pitch", "status": "built",
     "use": "Results by goal, with one group in focus and the others muted, so the eye lands on one proof.",
     "fields": {"title": "str", "groups": "[{title, metrics: [{value, label}], focus?: bool}]"}},
    {"id": "next_steps", "family": "pitch", "status": "built",
     "use": "Next steps as a vertical sequence with the current or first step highlighted, and a picture beside it.",
     "fields": {"title": "str", "steps": "[str]", "current": "int? (0-based)", "image": "str?", "body": "str?"}},
    {"id": "people", "family": "both", "status": "built",
     "use": "Contacts or team: 1-6 people with photo, name and role.",
     "fields": {"title": "str", "people": "[{name, role?, org?, image?, contact?}]"}},
    # planned
    {"id": "persona_pair", "family": "consulting", "status": "planned",
     "use": "Two personas side by side: photo, facts, needs, a quote each."},
    {"id": "timeline_images", "family": "consulting", "status": "planned",
     "use": "Three to five dated stages left to right, each with a picture and what changed."},
    {"id": "case_quote", "family": "consulting", "status": "planned",
     "use": "Case study: an attributed quote on the left, screenshots of the work on the right."},
    {"id": "rail_exhibit", "family": "consulting", "status": "planned",
     "use": "A left rail of 'traditional approach' and 'new opportunity' boxes, then the main exhibit."},
    {"id": "contents_parts", "family": "consulting", "status": "planned",
     "use": "Contents as 2-4 numbered parts with page numbers."},
    {"id": "stacked_blocks", "family": "consulting", "status": "planned",
     "use": "A vertical side label and 3-5 stacked, headed blocks of findings (a chapter summary)."},
    {"id": "two_exhibits", "family": "consulting", "status": "planned",
     "use": "Two related exhibits side by side, each with its own header and a conclusion box under it."},
    {"id": "ranking_table", "family": "consulting", "status": "planned",
     "use": "Ranked items per group (motivations by generation), with movers highlighted and a takeaways panel."},
    {"id": "category_scorecard", "family": "consulting", "status": "planned",
     "use": "One row of categories, each with an icon, a value per period and a trend marker."},
    {"id": "strategy_table", "family": "consulting", "status": "planned",
     "use": "Row groups (segments) × strategy × leading practice: the plan in one table."},
    {"id": "section_photo", "family": "both", "status": "planned",
     "use": "Section divider on a full-bleed photo with a part number."},
    {"id": "progressive_reveal", "family": "pitch", "status": "planned",
     "use": "The same slide twice: the problem, then the solution added with the problem dimmed."},
    {"id": "funnel", "family": "pitch", "status": "planned",
     "use": "A narrowing flow from many inputs to one goal, with the questions at each stage."},
]
BY_ID = {c["id"]: c for c in CATALOG}


# ---------------------------------------------------------------- helpers

def _top(ctx, out, s, width=None):
    """Header, then snap the content top to the baseline."""
    y = header(ctx, out, s, width=width) if (s.get("title") or s.get("eyebrow") or s.get("lead")) else ctx.grid.area[1]
    return ctx.grid.snap_y(y)


def _bold(st):
    from .fit import Style
    b = Style(**st.__dict__)
    b.weight = st.bold_weight
    return b


def _rule(x1, y, x2, color, w=1.0, name="Rule"):
    return {"kind": "line", "x1": x1, "y1": y, "x2": x2, "y2": y, "color": color, "w_pt": w, "name": name}


def _rect(x, y, w, h, fill, radius=0, name="Panel", line=None, line_w=1):
    return {"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "radius": radius, "name": name,
            **({"line": line, "line_w": line_w} if line else {})}


def _p(t, bold=False):
    return [{"runs": [(str(t), {"bold": True} if bold else {})], "bullet": None}]


def _best_pair(ctx, heads, hs, hw, bodies, bs, bw, avail, hsizes, bsizes, head_lines=2):
    """Heading and body sizes chosen together: largest body that fits, then largest heading ≥ it."""
    best = None
    for h_try in hsizes:
        hf = [fit(h, hs, hw, hs.lh * h_try * head_lines + 1, [h_try], max_lines=head_lines) for h in heads]
        if not all(f.fits for f in hf):
            continue
        hh = max((f.height for f in hf), default=0)
        b_s = [b for b in bsizes if b <= h_try] or [min(bsizes)]
        bsz, bf = fit_group(bodies, bs, bw, avail(hh), b_s)
        key = (all(f.fits for f in bf), bsz, max((f.lines for f in hf), default=1) == 1, h_try)
        if best is None or key > best[0]:
            best = (key, h_try, hf, hh, bsz, bf)
    if best is None:
        h_try = min(hsizes)
        hf = [fit(h, hs, hw, 400, [h_try]) for h in heads]
        hh = max((f.height for f in hf), default=0)
        bsz, bf = fit_group(bodies, bs, bw, avail(hh), [min(bsizes)])
        return h_try, hf, hh, bsz, bf
    return best[1:]


def _upto(ctx, limit, *roles):
    """Sizes for these roles, none above limit (numbers no bigger than the title: see unslop big_numbers)."""
    return [x for x in ctx.sizes(*roles) if x <= limit] or [min(ctx.sizes(*roles))]


def _warm(ctx):
    """A warm color for negative values: a warm theme accent, else one derived at accent1's lightness."""
    for k in ("accent2", "accent3", "accent4", "accent5", "accent6"):
        hx = ctx.deck.hexof(k)
        L, c, h = C.oklch(hx)
        if c > 0.08 and (h < 50 or h > 340):
            return k, hx
    L, c, h = C.oklch(ctx.deck.hexof("accent1"))
    return None, C.from_oklch(max(0.5, min(L, 0.62)), max(0.14, c), 27)


def _contain(data, x, y, w, h, align="center"):
    """Box for an image inside x, y, w, h without cropping."""
    from PIL import Image
    import io
    try:
        iw, ih = Image.open(io.BytesIO(data)).size
    except Exception:  # noqa: BLE001
        return x, y, w, h
    s = min(w / iw, h / ih)
    bw, bh = iw * s, ih * s
    bx = x + {"left": 0, "center": (w - bw) / 2, "right": w - bw}[align]
    return bx, y + (h - bh) / 2, bw, bh


# ---------------------------------------------------------------- exhibits in a region

def exhibit(ctx, out, ex, x, y, w, h, n):
    """Draw an exhibit in a region: chart (bars), table, stats, bullets or image."""
    ex = ex or {}
    if ex.get("chart"):
        return _bars(ctx, out, ex["chart"], x, y, w, h)
    if ex.get("table"):
        return _table(ctx, out, ex["table"], x, y, w, h, n)
    if ex.get("stats"):
        return _stats(ctx, out, ex["stats"], x, y, w, h)
    if ex.get("image"):
        data = image(ctx, out, ex["image"], "exhibit image")
        if data:
            bx, by, bw, bh = _contain(data, x, y, w, h, "left")
            out.add({"kind": "image", "data": data, "x": bx, "y": by, "w": bw, "h": bh, "name": "Exhibit image"})
        return
    content = ex.get("bullets") if ex.get("bullets") is not None else ex.get("body")
    if content:
        bs = ctx.body(ctx.sz["body"])
        paras = paragraphs(content)
        f = out.check(fit(paras, bs, w, h, ctx.sizes("body", "small")), "exhibit text")
        out.add(text(paras, bs.at(f.size), x, y, w, f.height + 4, name="Exhibit text"))


def _bars(ctx, out, ch, x, y, w, h):
    data = [d for d in (ch.get("data") or []) if isinstance(d.get("value"), (int, float))][:14]
    if not data:
        out.warn.append(f"slide {out.n}, chart: no numeric data.")
        return
    k = len(data)
    hi = ch.get("highlight")
    if hi is None:
        hi = max(range(k), key=lambda i: data[i]["value"])
    unit = ch.get("unit", "")
    vmax = max(d["value"] for d in data) or 1
    ls = ctx.body(ctx.sz["caption"])
    vs = ctx.heading(ctx.sz["small"], T._available_weight(ctx.theme["fonts"]["heading"]["family"], 700))
    vs.lh = 1.2
    label_h = ls.size * ls.lh * 2 + 6
    val_h = vs.size * vs.lh + 6
    top, bottom = y + val_h, y + h - label_h
    gap = max(8, min(ctx.grid.gutter, w / k * 0.3))
    bw = min((w - gap * (k - 1)) / k, 96)
    x0 = x + (w - (bw * k + gap * (k - 1))) / 2
    labels = [paragraphs(str(d.get("label", ""))) for d in data]
    lsz, lf = fit_group(labels, ls, bw + gap - 2, label_h, ctx.sizes("caption", "small", floor=ctx.min), max_lines=2)
    for i, d in enumerate(data):
        bh = max(2, (bottom - top) * d["value"] / vmax)
        bx = x0 + i * (bw + gap)
        out.add(_rect(bx, bottom - bh, bw, bh, "accent1" if i == hi else ctx.rule, 0, f"Bar {i + 1}"))
        val = f"{d['value']:,}" if not isinstance(d["value"], float) else f"{d['value']:,.1f}".rstrip("0").rstrip(".")
        out.add(text(_p(val + unit), vs, bx - gap / 2, bottom - bh - val_h, bw + gap, val_h,
                     color="text" if i == hi else "text2", align="center", anchor="bottom", name=f"Bar {i + 1} value"))
        out.add(text(labels[i], ls.at(lsz), bx - gap / 2 + 1, bottom + 6, bw + gap - 2, label_h, color="text2", align="center",
                     name=f"Bar {i + 1} label"))
    out.add(_rule(x0 - gap / 2, bottom, x0 + bw * k + gap * (k - 1) + gap / 2, ctx.rule, 1, "Baseline"))


def _table(ctx, out, tb, x, y, w, h, n):
    from .layouts import _is_num, _share
    cols = [str(c) for c in (tb.get("columns") or [])]
    rows = [[("" if v is None else str(v)) for v in r] for r in (tb.get("rows") or [])][:14]
    k = max([len(cols)] + [len(r) for r in rows] + [1])
    cols += [""] * (k - len(cols))
    rows = [r + [""] * (k - len(r)) for r in rows]
    px, py = 8, 5
    hs = _bold(ctx.body(ctx.sz["small"]))
    bs = ctx.body(ctx.sz["small"])
    bs.lh = hs.lh = 1.3
    numeric = [all(_is_num(r[j]) for r in rows if r[j]) and any(r[j] for r in rows) for j in range(k)]
    best = None
    for size in ctx.sizes("body", "small", "caption"):
        b, hh = bs.at(size), hs.at(size)
        need = [max([text_width(cols[j], hh)] + [text_width(r[j], b) for r in rows]) + 2 * px + 2 for j in range(k)]
        widths = _share(need, w)
        heights = []
        for ri, r in enumerate([cols] + rows):
            st = hh if ri == 0 else b
            lines = [measure([{"runs": parse(c), "bullet": None}], st, widths[j] - 2 * px)[1] for j, c in enumerate(r)]
            heights.append(max(lines) * st.lh * st.size + 2 * py)
        best = (size, widths, heights)
        if sum(heights) <= h:
            break
    size, widths, heights = best
    if sum(heights) > h:
        out.warn.append(f"slide {n}, table: {len(rows)} rows don't fit at {size:g} pt. Cut rows or columns.")
    out.add({"kind": "table", "x": x, "y": y, "w": w, "col_widths": widths, "row_heights": heights,
             "cells": [cols] + rows, "header_style": hs.at(size), "body_style": bs.at(size), "pad": (px, py),
             "align": ["right" if numeric[j] else "left" for j in range(k)], "rule": ctx.rule, "name": "Table"})


def _stats(ctx, out, stats, x, y, w, h):
    stats = stats[:4]
    k = max(1, len(stats))
    gap = ctx.grid.gutter
    cw = (w - gap * (k - 1)) / k
    vs = ctx.heading(ctx.sz["title"])
    vs.lh = 1.05
    ls = ctx.body(ctx.sz["small"])
    values = [_p(st.get("value", "")) for st in stats]
    vsz, vf = fit_group(values, vs, cw, vs.size * 1.2, _upto(ctx, ctx.title_size, "title", "heading", "subheading"), max_lines=1)
    labels = [paragraphs(st.get("label", "")) for st in stats]
    lsz, lf = fit_group(labels, ls, cw, h - vsz * 1.3 - 16, ctx.sizes("body", "small"))
    for i, st in enumerate(stats):
        cx = x + i * (cw + gap)
        out.add(_rule(cx, y, cx + cw, ctx.on("background", "accent1", "text"), 2, f"Stat {i + 1} rule"))
        out.add(text(values[i], vs.at(vsz), cx, y + 10, cw, vsz * 1.2, color=ctx.on("background", "accent1", "text"), name=f"Stat {i + 1}"))
        out.add(text(labels[i], ls.at(lsz), cx, y + 10 + vsz * 1.2 + 4, cw, lf[i].height + 4, color="text2", name=f"Stat {i + 1} label"))


# ---------------------------------------------------------------- consulting layouts

def exec_summary(ctx, s, n, variant=None):
    out = Out(ctx, n)
    top = _top(ctx, out, s)
    items = (s.get("findings") or [])[:5]
    k = max(1, len(items))
    bottom = ctx.bottom
    g = ctx.grid
    mx, mw = g.col(0, 1)
    hx, hw = g.col(1, 11)
    hs = _bold(ctx.body(ctx.sz["body"]))
    bs = ctx.body(ctx.sz["small"])
    heads = [paragraphs(it.get("headline", "")) for it in items]
    bodies = [paragraphs(it.get("points") or []) for it in items]
    gap = g.line * (0.75 if k <= 3 else 0.5)
    # Largest headline size, then largest points size, at which the whole stack fits (heights summed, not maxed).
    best = None
    for h_try in ctx.sizes("body", "small"):
        hf = [fit(h, hs, hw, hs.lh * h_try * 3 + 1, [h_try], max_lines=3) for h in heads]
        for b_try in [b for b in ctx.sizes("small", "caption", floor=ctx.min) if b <= h_try]:
            bf = [fit(b, bs, hw, 400, [b_try]) if b else None for b in bodies]
            total = sum(f.height + 6 for f in hf) + sum(f.height for f in bf if f) + gap * (k - 1)
            if all(f.fits for f in hf) and total <= bottom - top + 1:
                best = (h_try, hf, b_try, bf)
                break
        if best:
            break
    if best is None:
        h_try = min(ctx.sizes("body", "small"))
        b_try = ctx.min
        hf = [fit(h, hs, hw, 400, [h_try]) for h in heads]
        bf = [fit(b, bs, hw, 400, [b_try]) if b else None for b in bodies]
        out.warn.append(f"slide {n}, executive summary: {k} findings don't fit at {h_try:g}/{b_try:g} pt. Cut points or findings.")
    hsz, hf, bsz, bf = best or (h_try, hf, b_try, bf)
    y = top
    d = min(26, hsz * 1.45)
    for i, it in enumerate(items):
        mark = str(it.get("marker") or chr(65 + i))
        out.add({"kind": "rect", "shape": "ellipse", "x": mx + (mw - d) / 2, "y": y - 1, "w": d, "h": d, "fill": "accent1", "name": f"Marker {mark}"})
        ms = ctx.heading(round(d * 0.5), T._available_weight(ctx.theme["fonts"]["heading"]["family"], 700))
        ms.lh = 1.2
        out.add(text(_p(mark), ms, mx + (mw - d) / 2, y - 1, d, d, color=ctx.on("accent1", "background", "text"), align="center", anchor="middle", name=f"Marker {mark} label"))
        out.add(text(heads[i], hs.at(hsz), hx, y, hw, hf[i].height + 2, color="text", name=f"Finding {i + 1}"))
        yy = y + hf[i].height + 6
        if bodies[i]:
            out.add(text(bodies[i], bs.at(bsz), hx, yy, hw, bf[i].height + 4, color="text2", name=f"Finding {i + 1} points"))
            yy += bf[i].height
        y = g.snap_y(yy + gap)
        if i < k - 1:
            out.add(_rule(hx, y - gap / 2, hx + hw, ctx.rule, 1, f"Divider {i + 1}"))
    return out


def key_question(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    has_title = bool(s.get("title"))
    top = _top(ctx, out, s, width=g.col(0, 5)[1]) if has_title else g.area[1]
    bottom = ctx.bottom
    items = (s.get("context") or [])[:4]
    k = max(1, len(items))
    lx, lw = g.col(0, 5)
    hs = _bold(ctx.body(ctx.sz["small"]))
    bs = ctx.body(ctx.sz["small"])
    heads = [paragraphs(it.get("title", "")) for it in items]
    bodies = [paragraphs(it.get("text", "")) for it in items]
    gap = g.line * 0.5
    hsz, hf, hh, bsz, bf = _best_pair(ctx, heads, hs, lw, bodies, bs, lw,
                                      lambda hh: (bottom - top - gap * (k - 1)) / k - hh - 4,
                                      ctx.sizes("body", "small"), ctx.sizes("small", "caption"))
    y = top
    for i in range(len(items)):
        out.add(_rule(lx, y, lx + lw, ctx.rule if i else ctx.on("background", "accent1", "text"), 2 if i == 0 else 1, f"Context {i + 1} rule"))
        out.add(text(heads[i], hs.at(hsz), lx, y + 6, lw, hf[i].height + 2, color=ctx.on("background", "accent1", "text"), name=f"Context {i + 1}"))
        out.add(text(bodies[i], bs.at(bsz), lx, y + 6 + hf[i].height + 4, lw, bf[i].height + 4, name=f"Context {i + 1} text"))
        y = g.snap_y(y + 6 + hf[i].height + 4 + bf[i].height + gap)
    # the question, large, in an accent panel to the slide's right edge
    px = g.col(6)[0] - g.gutter / 2
    out.add(_rect(px, 0, ctx.W - px, ctx.H, "accent1", 0, "Question panel"))
    qx, qw = g.col(7, 5)
    # Never louder than the slide's title (unslop undue_scale); without a title, the deck's title size.
    qs = ctx.heading(ctx.title_size)
    qp = paragraphs(s.get("question", ""))
    steps = [z for z in ctx.sizes("title", "heading", "subheading", "body") if z <= ctx.title_size] or [ctx.title_size]
    f = out.check(fit(qp, qs, qw, g.area[3], steps, max_lines=7), "question")
    out.add(text(qp, qs.at(f.size), qx, (ctx.H - f.height) / 2, qw, f.height + 4, color=ctx.on("accent1", "background", "text", need=4.5), name="Question"))
    return out


def exhibit_sidebar(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    ex, ew = g.col(0, 8)
    top = _top(ctx, out, s, width=ew)
    style = s.get("sidebar_style") or "dark"
    px = g.col(8)[0] - g.gutter / 2 + 4
    bg, fg = (("text", "background") if style == "dark" else ("background2", "text"))
    out.add(_rect(px, 0, ctx.W - px, ctx.H, bg, 0, "Key results panel"))
    sx = px + g.gutter
    sw = ctx.W - g.margin["right"] - sx
    ts = ctx.eyebrow_style()
    sy = g.area[1]
    out.add(text(_p(s.get("sidebar_title") or "Key results"), ts, sx, sy, sw, ts.size * 1.3, color=ctx.on(bg, "accent1", fg), name="Sidebar title"))
    sy += ts.size * 1.3 + g.unit * 2
    bs = ctx.body(ctx.sz["small"])
    paras = paragraphs(s.get("sidebar") or [])
    f = out.check(fit(paras, bs, sw, ctx.bottom - sy, ctx.sizes("body", "small", "caption")), "sidebar")
    out.add(text(paras, bs.at(f.size), sx, sy, sw, f.height + 4, color=fg, bullet_color=ctx.on(bg, "accent1", fg), name="Key results"))
    exhibit(ctx, out, s.get("exhibit") or {}, ex, top, ew, ctx.bottom - top, n)
    return out


def options_matrix(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    opts = (s.get("options") or [])[:4]
    crit = (s.get("criteria") or [])[:5]
    cells = s.get("cells") or []
    k = max(1, len(opts))
    lx, lw = g.col(0, 2)
    ox = g.col(2)[0]
    ow = (ctx.W - g.margin["right"] - ox - g.gutter * (k - 1)) / k
    has_icon = any(o.get("icon") for o in opts)
    hs = _bold(ctx.body(ctx.sz["body"]))
    heads = [paragraphs(o.get("title", "")) for o in opts]
    hsz, hf = fit_group(heads, hs, ow - (34 if has_icon else 0), hs.lh * ctx.sz["body"] * 2 + 1, ctx.sizes("body", "small"), max_lines=2)
    hh = max(max((f.height for f in hf), default=0), 26 if has_icon else 0)
    y = top
    for j, o in enumerate(opts):
        x = ox + j * (ow + g.gutter)
        ic = icon(ctx, o.get("icon"), x, y, 26) if has_icon else None
        if ic:
            out.add(ic)
        out.add(text(heads[j], hs.at(hsz), x + (34 if has_icon else 0), y, ow - (34 if has_icon else 0), hh, anchor="middle", name=f"Option {j + 1}"))
    y = g.snap_y(y + hh + g.unit * 2)
    out.add(_rule(lx, y, ctx.W - g.margin["right"], "text", 2, "Header rule"))
    footer = s.get("footer")
    ls = ctx.eyebrow_style()
    ls.size = max(ctx.min, ctx.sz["caption"])
    bs = ctx.body(ctx.sz["small"])
    grid_cells = [[paragraphs(str((cells[i] if i < len(cells) else [])[j] if j < len(cells[i] if i < len(cells) else []) else "")) for j in range(k)] for i in range(len(crit))]
    flat = [c for row in grid_cells for c in row]
    avail = ctx.bottom - y - g.unit * 2 - (g.line * 1.5 if footer else 0)
    bsz, _ = fit_group(flat or [_p("")], bs, ow, max(20, avail / max(1, len(crit)) - g.unit * 2), ctx.sizes("small", "caption"))
    yy = y + g.unit * 2
    for i, c in enumerate(crit):
        rh = max([measure(grid_cells[i][j], bs.at(bsz), ow)[0] for j in range(k)] + [ls.size * 1.3])
        out.add(text(_p(c), ls, lx, yy, lw, rh, color=ctx.on("background", "accent1", "text2"), name=f"Criterion {i + 1}"))
        for j in range(k):
            out.add(text(grid_cells[i][j], bs.at(bsz), ox + j * (ow + g.gutter), yy, ow, rh + 4, name=f"Cell {i + 1}.{j + 1}"))
        yy = g.snap_y(yy + rh + g.unit * 2)
        if i < len(crit) - 1:
            out.add(_rule(lx, yy - g.unit, ctx.W - g.margin["right"], ctx.rule, 1, f"Row rule {i + 1}"))
    if yy > ctx.bottom + 1:
        out.warn.append(f"slide {n}, options matrix: cell text runs {yy - ctx.bottom:.0f} pt past the grid. Shorten the cells.")
    if footer:
        fy = max(yy, ctx.bottom - g.line * 1.25)
        out.add(_rule(lx, fy, ctx.W - g.margin["right"], "text", 2, "Footer rule"))
        fs = _bold(ctx.body(ctx.sz["small"]))
        for j, t in enumerate(footer[:k]):
            out.add(text(_p(t), fs, ox + j * (ow + g.gutter), fy + 6, ow, fs.size * 1.4, color=ctx.on("background", "accent1", "text"), name=f"Footer {j + 1}"))
    return out


def heatmap(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    has_side = bool(s.get("takeaways"))
    span = 8 if has_side else 12
    mx, mw = g.col(0, span)
    top = _top(ctx, out, s, width=mw)
    rows, cols = (s.get("rows") or [])[:6], (s.get("columns") or [])[:12]
    vals = s.get("values") or []
    unit = s.get("unit", "")
    nums = [v for r in vals for v in r if isinstance(v, (int, float))]
    lim = max([abs(v) for v in nums] + [1])
    th = s.get("thresholds") or [-lim / 2, 0, lim / 2]
    warm_role, warm = _warm(ctx)
    cool = ctx.deck.hexof("accent1")
    bg = ctx.deck.hexof("background")

    def fill(v):
        if not isinstance(v, (int, float)):
            return ctx.deck.hexof("background2")
        if abs(v) < 1e-9 or (len(th) >= 3 and th[0] < v < th[-1] and abs(v) <= abs(th[1]) + 1e-9):
            return ctx.deck.hexof("background2")
        base = cool if v > 0 else warm
        strong = (v >= th[-1]) if v > 0 else (v <= th[0])
        return base if strong else _mix(base, bg, 0.45)

    groups = s.get("column_groups") or []
    lx, lw = g.col(0, 2) if span == 12 else (mx, g.col(0, 2)[1])
    gx = lx + lw + g.gutter / 2
    gw = mx + mw - gx
    k = max(1, len(cols))
    cw = gw / k
    ls = ctx.body(ctx.sz["small"])
    hs = _bold(ctx.body(ctx.sz["caption"]))
    y = top
    if groups:
        x = gx
        gs = _bold(ctx.body(ctx.sz["small"]))
        for gi, gr in enumerate(groups):
            sp = int(gr.get("span", 1))
            out.add(text(_p(gr.get("title", "")), gs, x + 2, y, cw * sp - 4, gs.size * 2.6, align="center", anchor="bottom", name=f"Group {gi + 1}"))
            out.add(_rule(x + 3, y + gs.size * 2.6 + 3, x + cw * sp - 3, "text", 1, f"Group {gi + 1} rule"))
            x += cw * sp
        y += gs.size * 2.6 + 10
    hsz, hf = fit_group([paragraphs(c) for c in cols], hs, cw - 4, hs.size * 2.6, ctx.sizes("caption", "small", floor=ctx.min), max_lines=2)
    for j, c in enumerate(cols):
        out.add(text(paragraphs(c), hs.at(hsz), gx + j * cw + 2, y, cw - 4, hsz * 2.7, align="center", anchor="bottom", color="text2", name=f"Column {j + 1}"))
    y += hsz * 2.7 + 6
    legend_h = ctx.sz["caption"] * 3.2
    rh = min(g.line * 2, (ctx.bottom - y - legend_h - g.unit * 2) / max(1, len(rows)))
    vs = _bold(ctx.body(ctx.sz["small"]))
    for i, r in enumerate(rows):
        ry = y + i * rh
        out.add(text(paragraphs(r), ls, lx, ry, lw, rh, anchor="middle", name=f"Row {i + 1}"))
        for j in range(k):
            v = vals[i][j] if i < len(vals) and j < len(vals[i]) else ""
            f = fill(v)
            out.add(_rect(gx + j * cw + 1.5, ry + 1.5, cw - 3, rh - 3, f, 2, f"Cell {i + 1}.{j + 1}"))
            label = (f"{v:+g}{unit}" if v else f"~0{unit}") if isinstance(v, (int, float)) else str(v)
            tc = "text" if C.contrast(ctx.deck.hexof("text"), f) >= C.contrast(ctx.deck.hexof("background"), f) else "background"
            out.add(text(_p(label), vs.at(min(ctx.sz["small"], vs.size)), gx + j * cw + 2, ry, cw - 4, rh, color=tc, align="center", anchor="middle", name=f"Value {i + 1}.{j + 1}"))
    # legend
    ly = y + len(rows) * rh + g.unit * 2
    sg = lambda v: f"{v:+g}" if v else "0"  # noqa: E731
    bins = [(f"{sg(th[0])}{unit} or less", warm), (f"{sg(th[0])} to {sg(th[1])}{unit}", _mix(warm, bg, 0.45)),
            (f"about {sg(th[1])}{unit}", ctx.deck.hexof("background2")), (f"{sg(th[1])} to {sg(th[-1])}{unit}", _mix(cool, bg, 0.45)),
            (f"{sg(th[-1])}{unit} or more", cool)]
    cs = ctx.body(ctx.sz["caption"])
    x, yy = gx, ly
    for label, col in bins:
        tw = text_width(label, cs) + 4
        if x + 18 + tw > gx + gw + 1 and x > gx:
            x, yy = gx, yy + cs.size * 1.5
        out.add(_rect(x, yy + 2, 14, 10, col, 2, "Legend swatch"))
        out.add(text(_p(label), cs, x + 18, yy, tw, cs.size * 1.4, color="text2", name="Legend label"))
        x += 18 + tw + 10
    if s.get("legend_title"):
        f = fit(_p(s["legend_title"]), cs, lw - 4, cs.size * 2.8, [cs.size], max_lines=2)
        out.add(text(_p(s["legend_title"]), cs, lx, ly, lw - 4, f.height + 2, color="text2", name="Legend title"))
    if has_side:
        s2 = {"sidebar": s["takeaways"], "sidebar_title": s.get("sidebar_title") or "Key results", "sidebar_style": s.get("sidebar_style", "dark")}
        side = exhibit_sidebar(ctx, {**s2, "title": None, "exhibit": {}}, n)
        out.el[:0] = [e for e in side.el]
        out.warn += side.warn
    return out


def table_bars(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    cols = [str(c) for c in (s.get("columns") or [])]
    rows = (s.get("rows") or [])[:8]
    series = s.get("series") or []
    unit = s.get("unit", "")
    bx, bw = g.col(9, 3)
    tx, tw = g.col(0, 9)
    k = 1 + len(cols)
    ls = _bold(ctx.body(ctx.sz["small"]))
    cs = ctx.body(ctx.sz["small"])
    hs = ctx.eyebrow_style()
    hs.size = max(ctx.min, ctx.sz["caption"])
    need = [max([text_width(str(r.get("label", "")), ls) for r in rows] + [text_width((s.get("label_title") or "").upper(), hs)]) + 16]
    for j, c in enumerate(cols):
        need.append(max([text_width(str((r.get("cells") or [""] * len(cols))[j] if j < len(r.get("cells") or []) else ""), cs) for r in rows] + [text_width(c.upper(), hs)]) + 16)
    from .layouts import _share
    widths = _share(need, tw)
    y = top
    heads = [s.get("label_title") or ""] + cols
    x = tx
    for j, hd in enumerate(heads):
        out.add(text(_p(hd), hs, x, y, widths[j] - 8, hs.size * 2.6, color="text2", anchor="bottom", name=f"Header {j + 1}"))
        x += widths[j]
    out.add(text(_p(s.get("bar_title") or ""), hs, bx, y, bw, hs.size * 2.6, color="text2", anchor="bottom", name="Bar header"))
    y += hs.size * 2.6 + 6
    out.add(_rule(tx, y, bx + bw, "text", 2, "Header rule"))
    vals = [v for r in rows for v in (r.get("values") or []) if isinstance(v, (int, float))]
    vmax = max(vals + [1e-9])
    avail = ctx.bottom - y - (cs.size * 2 if series else 0)
    rh = max(g.line, min(g.line * 2, g.snap_y(avail / max(1, len(rows)), up=True)))
    vs = _bold(ctx.body(ctx.sz["caption"]))
    roles = ["accent1", ctx.rule]
    for i, r in enumerate(rows):
        ry = y + i * rh
        x = tx
        cells = [str(r.get("label", ""))] + [str(c) for c in (r.get("cells") or [])]
        for j in range(k):
            st = ls if j == 0 else cs
            out.add(text(paragraphs(cells[j] if j < len(cells) else ""), st, x, ry, widths[j] - 8, rh, anchor="middle", name=f"Row {i + 1} cell {j + 1}"))
            x += widths[j]
        vs_r = [v for v in (r.get("values") or []) if isinstance(v, (int, float))][:2]
        if vs_r:
            label = " / ".join(f"{v:g}{unit}" for v in vs_r)
            lw = text_width(max((" / ".join(f"{v:g}{unit}" for v in (q.get("values") or [])[:2] if isinstance(v, (int, float))) for q in rows), key=len), vs) + 8
            bh = min(8, (rh - 8) / len(vs_r) - 2)
            block = len(vs_r) * bh + (len(vs_r) - 1) * 2
            by0 = ry + (rh - block) / 2
            L = [max(2, (bw - lw) * v / vmax) for v in vs_r]
            for si, v in enumerate(vs_r):
                out.add(_rect(bx, by0 + si * (bh + 2), L[si], bh, roles[si], 0, f"Row {i + 1} bar {si + 1}"))
            out.add(text(_p(label), vs, bx + max(L) + 6, ry, lw, rh, color="text2", anchor="middle", name=f"Row {i + 1} values"))
        if i < len(rows) - 1:
            out.add(_rule(tx, ry + rh, bx + bw, ctx.rule, 1, f"Row rule {i + 1}"))
    if series:
        ly = y + len(rows) * rh + g.unit * 2
        x = bx
        lsz = ctx.body(ctx.sz["caption"])
        for si, name in enumerate(series[:2]):
            out.add(_rect(x, ly + 3, 12, 8, roles[si], 0, "Legend swatch"))
            tw2 = text_width(name, lsz) + 6
            out.add(text(_p(name), lsz, x + 16, ly, tw2, lsz.size * 1.4, color="text2", name="Legend"))
            x += 16 + tw2 + 10
    if y + len(rows) * rh > ctx.bottom + 1:
        out.warn.append(f"slide {n}, table with bars: {len(rows)} rows don't fit. Cut rows.")
    return out


def segment_matrix(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    rl, cl = (s.get("row_labels") or [])[:4], (s.get("column_labels") or [])[:4]
    cells = s.get("cells") or []
    nr, nc = max(1, len(rl)), max(1, len(cl))
    lx, lw = g.col(0, 2)
    gx = g.col(2)[0]
    cw = (ctx.W - g.margin["right"] - gx - g.gutter * (nc - 1) * 0.5) / nc
    hs = ctx.eyebrow_style()
    y = top
    for j, c in enumerate(cl):
        x = gx + j * (cw + g.gutter * 0.5)
        out.add(_rect(x, y, cw, hs.size * 2, "background2", 2, f"Column header {j + 1}"))
        out.add(text(_p(c), hs, x + 8, y, cw - 16, hs.size * 2, color="text", anchor="middle", name=f"Column {j + 1}"))
    y += hs.size * 2 + g.unit
    rh = (ctx.bottom - y - g.unit * (nr - 1)) / nr
    ts = _bold(ctx.body(ctx.sz["small"]))
    bs = ctx.body(ctx.sz["caption"])
    badge = _bold(ctx.body(ctx.sz["caption"]))
    pad = 8
    cell = lambda i, j: cells[i][j] if i < len(cells) and j < len(cells[i]) else {}  # noqa: E731
    bw_of = lambda c: text_width(str(c["badge"]), badge) + 14 if c.get("badge") else 0  # noqa: E731
    heads = [(i, j, _p(cell(i, j).get("title", ""))) for i in range(nr) for j in range(nc)]
    hsz, hf = fit_group([h for *_, h in heads], ts, cw - 2 * pad - 60, ts.size * ts.lh * 2 + 1, ctx.sizes("small", "caption", floor=ctx.min), max_lines=2)
    head_h = max((f.height for f in hf), default=0)
    room = rh - 2 * pad - head_h - 4
    stacked = [[{"runs": parse(str(t)), "bullet": None} for t in (cell(i, j).get("lines") or [])] for i in range(nr) for j in range(nc)]
    bsz, bf = fit_group(stacked or [_p("")], bs, cw - 2 * pad, room, ctx.sizes("small", "caption", floor=ctx.min))
    joined = not all(f.fits for f in bf)
    if joined:
        stacked = [[{"runs": parse("  ·  ".join(str(t) for t in (cell(i, j).get("lines") or []))), "bullet": None}] for i in range(nr) for j in range(nc)]
        bsz, bf = fit_group(stacked, bs, cw - 2 * pad, room, ctx.sizes("small", "caption", floor=ctx.min))
        if not all(f.fits for f in bf):
            out.warn.append(f"slide {n}, segment matrix: cell facts don't fit at {bsz:g} pt. Cut facts or rows.")
    for i in range(nr):
        ry = y + i * (rh + g.unit)
        out.add(text(paragraphs(rl[i] if i < len(rl) else ""), _bold(ctx.body(ctx.sz["small"])), lx, ry, lw, rh, anchor="middle", name=f"Row {i + 1}"))
        for j in range(nc):
            c = cell(i, j)
            x = gx + j * (cw + g.gutter * 0.5)
            hi = bool(c.get("highlight"))
            out.add(_rect(x, ry, cw, rh, "background", 2, f"Cell {i + 1}.{j + 1}", line="accent1" if hi else ctx.rule, line_w=2 if hi else 1))
            bwid = bw_of(c)
            out.add(text(heads[i * nc + j][2], ts.at(hsz), x + pad, ry + pad, cw - 2 * pad - (bwid + 6 if bwid else 0), head_h + 2, name=f"Cell {i + 1}.{j + 1} title"))
            if bwid:
                out.add(_rect(x + cw - bwid - pad, ry + pad, bwid, badge.size * 1.7, "accent1", badge.size * 0.85, f"Badge {i + 1}.{j + 1}"))
                out.add(text(_p(c["badge"]), badge, x + cw - bwid - pad, ry + pad, bwid, badge.size * 1.7, color=ctx.on("accent1", "background", "text"), align="center", anchor="middle", name=f"Badge {i + 1}.{j + 1} label"))
            k2 = i * nc + j
            if stacked[k2]:
                out.add(text(stacked[k2], bs.at(bsz), x + pad, ry + pad + head_h + 4, cw - 2 * pad, room, color="text2", name=f"Cell {i + 1}.{j + 1} facts"))
    return out


def sparkline_rows(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    rows = (s.get("rows") or [])[:5]
    k = max(1, len(rows))
    unit = s.get("unit", "")
    lx, lw = g.col(0, 3)
    px, pw = g.col(3, 5)
    cx, cw = g.col(8, 4)
    allv = [v for r in rows for v in (r.get("series") or []) if isinstance(v, (int, float))]
    lo, hi = (min(allv), max(allv)) if allv else (0, 1)
    if hi - lo < 1e-9:
        hi = lo + 1
    cs = ctx.body(ctx.sz["caption"])
    vs = _bold(ctx.body(ctx.sz["caption"]))
    xl_h = cs.size * 1.6 if s.get("x_labels") else 0
    rh = (ctx.bottom - top - xl_h) / k
    ls = _bold(ctx.body(ctx.sz["body"]))
    bs = ctx.body(ctx.sz["small"])
    pts = [paragraphs(r.get("points") or []) for r in rows]
    bsz, bf = fit_group(pts, bs, pw, rh - g.unit * 2, ctx.sizes("small", "caption"))
    has_icon = any(r.get("icon") for r in rows)
    sers = [[v for v in (r.get("series") or []) if isinstance(v, (int, float))] for r in rows]
    first_w = max([text_width(f"{q[0]:g}{unit}", cs) for q in sers if q] + [0]) + 6
    last_w = max([text_width(f"{q[-1]:g}{unit}", vs) for q in sers if q] + [0]) + 8
    x0, x1 = cx + first_w, cx + cw - last_w
    for i, r in enumerate(rows):
        ry = top + i * rh
        out.add(_rule(lx, ry, cx + cw, ctx.rule if i else "text", 1 if i else 2, f"Row {i + 1} rule"))
        ic = icon(ctx, r.get("icon"), lx, ry + 8, 22) if has_icon else None
        if ic:
            out.add(ic)
        out.add(text(paragraphs(r.get("label", "")), ls, lx + (30 if has_icon else 0), ry + 6, lw - (30 if has_icon else 0), rh - 12, name=f"Row {i + 1} label"))
        out.add(text(pts[i], bs.at(bsz), px, ry + 6, pw, rh - 12, color="text2", name=f"Row {i + 1} points"))
        ser = sers[i]
        if len(ser) >= 2:
            y0, y1 = ry + rh - 10, ry + 12

            def P(t, v, ser=ser, y0=y0, y1=y1):
                return x0 + (x1 - x0) * t / (len(ser) - 1), y0 + (y1 - y0) * (v - lo) / (hi - lo)
            for t in range(len(ser) - 1):
                a, b = P(t, ser[t]), P(t + 1, ser[t + 1])
                out.add({"kind": "line", "x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "color": "accent1", "w_pt": 2, "name": f"Row {i + 1} line {t + 1}"})
            ex, ey = P(len(ser) - 1, ser[-1])
            out.add({"kind": "rect", "shape": "ellipse", "x": ex - 3, "y": ey - 3, "w": 6, "h": 6, "fill": "accent1", "name": f"Row {i + 1} end"})
            out.add(text(_p(f"{ser[-1]:g}{unit}"), vs, ex + 6, ey - vs.size * 0.7, last_w, vs.size * 1.4, color="text", name=f"Row {i + 1} last value"))
            sx, sy = P(0, ser[0])
            out.add(text(_p(f"{ser[0]:g}{unit}"), cs, cx, sy - cs.size * 0.7, first_w - 4, cs.size * 1.4, color="text2", align="right", name=f"Row {i + 1} first value"))
    if s.get("x_labels"):
        xl = s["x_labels"]
        yb = top + k * rh + 3
        out.add(text(_p(str(xl[0])), cs, x0 - 30, yb, 60, cs.size * 1.4, color="text2", align="center", name="First period"))
        out.add(text(_p(str(xl[-1])), cs, x1 - 30, yb, 60, cs.size * 1.4, color="text2", align="center", name="Last period"))
    return out


# ---------------------------------------------------------------- pitch layouts

def scr(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s) if s.get("title") else g.area[1]
    parts = [("Situation", s.get("situation", "")), ("Complication", s.get("complication", "")), ("Resolution", s.get("resolution", ""))]
    parts = [(lab, txt) for lab, txt in parts if txt]
    k = max(1, len(parts))
    lx, lw = g.col(0, 3)
    tx, tw = g.col(3, 9)
    roles = ["accent1", "accent2", "accent3"]
    labs = [r if C.contrast(ctx.deck.hexof(r), ctx.deck.hexof("background")) >= 3 else "text" for r in roles]
    bs = ctx.body(ctx.sz["body"])
    bodies = [paragraphs(t) for _, t in parts]
    gap = g.line
    bsz, bf = fit_group(bodies, bs, tw, (ctx.bottom - top - gap * (k - 1)) / k, ctx.sizes("subheading", "body", "small"))
    ls = ctx.heading(bsz, T._available_weight(ctx.theme["fonts"]["heading"]["family"], 700))
    y = top
    for i, (lab, _) in enumerate(parts):
        out.add(_rule(lx, y, tx + tw, labs[i], 2, f"{lab} rule"))
        out.add(text(_p(lab), ls, lx, y + 8, lw, ls.size * 1.4, color=labs[i], name=lab))
        out.check(bf[i], lab.lower())
        out.add(text(bodies[i], bs.at(bsz), tx, y + 8, tw, bf[i].height + 4, name=f"{lab} text"))
        y = g.snap_y(y + 8 + max(bf[i].height, ls.size * 1.4) + gap)
    return out


def dilemma(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    sides = [s.get("left") or {}, s.get("right") or {}]
    roles = ["accent1", "accent2"]
    labs = [r if C.contrast(ctx.deck.hexof(r), ctx.deck.hexof("background")) >= 3 else "text" for r in roles]
    ls = ctx.heading(ctx.sz["subheading"], T._available_weight(ctx.theme["fonts"]["heading"]["family"], 700))
    vs = ctx.heading(ctx.title_size)
    vs.lh = 1.0
    cs = ctx.body(ctx.sz["small"])
    values = [_p(sd.get("value", "")) for sd in sides]
    _, w6 = g.col(0, 6)
    vsz, _ = fit_group(values, vs, w6 - g.gutter, vs.size * 1.1, _upto(ctx, ctx.title_size, "title", "heading"), max_lines=1)
    caps = [paragraphs(sd.get("caption", "")) for sd in sides]
    block = ls.size * 1.4 + g.unit * 2 + vsz * 1.05 + g.unit * 2
    csz, cf = fit_group(caps, cs, w6 - g.gutter, ctx.bottom - top - block, ctx.sizes("body", "small"))
    total = block + max((f.height for f in cf), default=0)
    y0 = top + max(0, (ctx.bottom - top - total) / 2)
    for i, sd in enumerate(sides):
        x, w = g.col(6 * i, 6)
        if i:
            x += g.gutter / 2
            w -= g.gutter / 2
        else:
            w -= g.gutter / 2
        y = y0
        out.add(text(_p(sd.get("label", "")), ls, x, y, w, ls.size * 1.4, color=labs[i], name=f"Side {i + 1} label"))
        y += ls.size * 1.4 + g.unit * 2
        out.add(text(values[i], vs.at(vsz), x, y, w, vsz * 1.05, color=labs[i], name=f"Side {i + 1} value"))
        y += vsz * 1.05 + g.unit * 2
        out.add(text(caps[i], cs.at(csz), x, y, w, cf[i].height + 4, color="text2", name=f"Side {i + 1} caption"))
    mid = g.col(6)[0] - g.gutter / 2
    out.add({"kind": "line", "x1": mid, "y1": y0, "x2": mid, "y2": y0 + total, "color": ctx.rule, "w_pt": 1, "name": "Divider"})
    return out


def feature_trio(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    items = (s.get("items") or [])[:4]
    k = max(1, len(items))
    span = 12 // k if 12 % k == 0 else None
    cws = [g.col(i * span, span) for i in range(k)] if span else [(g.area[0] + i * (g.area[2] + g.gutter) / k, (g.area[2] + g.gutter) / k - g.gutter) for i in range(k)]
    es = ctx.eyebrow_style()
    hs = ctx.heading(ctx.sz["subheading"])
    heads = [paragraphs(it.get("title", "")) for it in items]
    hsz, hf = fit_group(heads, hs, cws[0][1] - 8, hs.lh * ctx.sz["subheading"] * 3 + 1, ctx.sizes("subheading", "body"), max_lines=3)
    hh = max((f.height for f in hf), default=0)
    bs = ctx.body(ctx.sz["small"])
    bodies = [paragraphs(it.get("text", "")) for it in items]
    bsz, bf = fit_group(bodies, bs, cws[0][1] - 8, g.line * 3, ctx.sizes("small", "caption"))
    bh = max((f.height for f in bf), default=0) if any(bodies) else 0
    for i, it in enumerate(items):
        x, w = cws[i]
        if i:
            out.add({"kind": "line", "x1": x - g.gutter / 2, "y1": top, "x2": x - g.gutter / 2, "y2": ctx.bottom, "color": ctx.rule, "w_pt": 1, "name": f"Divider {i}"})
        y = top
        out.add(text(_p(it.get("label", "")), es, x, y, w, es.size * 1.3, color=ctx.on("background", "accent1", "text2"), name=f"Item {i + 1} label"))
        y += es.size * 1.3 + g.unit
        out.add(text(heads[i], hs.at(hsz), x, y, w - 8, hh + 2, name=f"Item {i + 1} claim"))
        y = g.snap_y(y + hh + g.unit)
        if bodies[i]:
            out.add(text(bodies[i], bs.at(bsz), x, y, w - 8, bf[i].height + 4, color="text2", name=f"Item {i + 1} text"))
        y = g.snap_y(y + bh + g.unit * 2)
        if it.get("image"):
            data = image(ctx, out, it["image"], f"item {i + 1} image")
            if data:
                bx, by, bw2, bh2 = _contain(data, x, y, w - 8, ctx.bottom - y, "left")
                out.add({"kind": "image", "data": data, "x": bx, "y": y, "w": bw2, "h": bh2, "name": f"Item {i + 1} image"})
        elif it.get("icon"):
            ic = icon(ctx, it["icon"], x, y, 40)
            if ic:
                out.add(ic)
    return out


def results_focus(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    groups = (s.get("groups") or [])[:4]
    k = max(1, len(groups))
    focus = next((i for i, gr in enumerate(groups) if gr.get("focus")), k - 1)
    muted = _mix(ctx.deck.hexof("text"), ctx.deck.hexof("background"), 0.3)
    span = 12 // k if 12 % k == 0 else 4
    hs = _bold(ctx.body(ctx.sz["body"]))
    heads = [paragraphs(gr.get("title", "")) for gr in groups]
    _, w = g.col(0, span)
    hsz, hf = fit_group(heads, hs, w, hs.lh * ctx.sz["body"] * 3 + 1, ctx.sizes("body", "small"), max_lines=3)
    hh = max((f.height for f in hf), default=0)
    vs = ctx.heading(ctx.sz["title"])
    vs.lh = 1.05
    ls = ctx.body(ctx.sz["small"])
    vals = [_p(m.get("value", "")) for gr in groups for m in (gr.get("metrics") or [])[:3]]
    vsz, _ = fit_group(vals or [_p("")], vs, w, vs.size * 1.2, ctx.sizes("title", "heading", "subheading"), max_lines=1)
    for i, gr in enumerate(groups):
        x, w = g.col(i * span, span)
        on = i == focus
        y = top
        out.add(_rule(x, y, x + w, "accent1" if on else muted, 2, f"Group {i + 1} rule"))
        out.add(text(heads[i], hs.at(hsz), x, y + 8, w, hh + 2, color="text" if on else muted, name=f"Group {i + 1}"))
        y = g.snap_y(y + 8 + hh + g.unit * 3)
        for j, m in enumerate((gr.get("metrics") or [])[:3]):
            out.add(text(_p(m.get("value", "")), vs.at(vsz), x, y, w, vsz * 1.15, color=ctx.on("background", "accent1", "text") if on else muted, name=f"Group {i + 1} metric {j + 1}"))
            y += vsz * 1.15
            lp = paragraphs(m.get("label", ""))
            f = fit(lp, ls, w, g.line * 3, ctx.sizes("small", "caption"))
            out.add(text(lp, ls.at(f.size), x, y, w, f.height + 4, color="text2" if on else muted, name=f"Group {i + 1} metric {j + 1} label"))
            y = g.snap_y(y + f.height + g.unit * 3)
        if y > ctx.bottom + 1:
            out.warn.append(f"slide {n}, results: group {i + 1} runs past the grid. Fewer metrics or shorter labels.")
    return out


def next_steps(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    has_side = bool(s.get("image") or s.get("body"))
    lx, lw = g.col(0, 4 if has_side else 6)
    top = _top(ctx, out, s)
    steps = (s.get("steps") or [])[:7]
    k = max(1, len(steps))
    cur = s.get("current", 0)
    arrow = 14
    bh = (ctx.bottom - top - arrow * (k - 1)) / k
    bh = min(bh, g.line * 2.5)
    bs = ctx.body(ctx.sz["body"])
    paras = [paragraphs(t) for t in steps]
    bsz, bf = fit_group(paras, bs, lw - 24, bh - 8, ctx.sizes("body", "small", "caption"))
    y = top
    for i, p in enumerate(paras):
        on = i == cur
        out.add(_rect(lx, y, lw, bh, "accent1" if on else "background2", 2, f"Step {i + 1}"))
        out.add(text(p, (_bold(bs) if on else bs).at(bsz), lx + 12, y, lw - 24, bh, color=ctx.on("accent1", "background", "text") if on else "text",
                     anchor="middle", name=f"Step {i + 1} text"))
        if i < k - 1:
            ax = lx + lw / 2
            out.add({"kind": "line", "x1": ax, "y1": y + bh + 2, "x2": ax, "y2": y + bh + arrow - 2, "color": ctx.rule, "w_pt": 1.5, "arrow": True, "name": f"Step {i + 1} arrow"})
        y += bh + arrow
    if has_side:
        rx, rw = g.col(5, 7)
        if s.get("image"):
            data = image(ctx, out, s["image"], "image")
            if data:
                bx, by, bw2, bh2 = _contain(data, rx, top, rw, ctx.bottom - top, "left")
                out.add({"kind": "image", "data": data, "x": bx, "y": by, "w": bw2, "h": bh2, "name": "Image"})
        elif s.get("body"):
            p = paragraphs(s["body"])
            f = out.check(fit(p, ctx.body(ctx.sz["body"]), rw, ctx.bottom - top, ctx.sizes("body", "small")), "body")
            out.add(text(p, ctx.body(f.size), rx, top, rw, f.height + 4, name="Body"))
    return out


def people(ctx, s, n, variant=None):
    out = Out(ctx, n)
    g = ctx.grid
    top = _top(ctx, out, s)
    ppl = (s.get("people") or [])[:6]
    k = max(1, len(ppl))
    span = {1: 4, 2: 4, 3: 4, 4: 3, 5: 2, 6: 2}[k]
    total = k * span
    start = (12 - total) // 2
    d = min(g.col(0, span)[1] - 16, ctx.bottom - top - g.line * 4, 140)
    ns = _bold(ctx.body(ctx.sz["body"]))
    rs = ctx.body(ctx.sz["small"])
    block = d + g.unit * 3 + ns.size * 1.4 + rs.size * 1.35 * 3
    y0 = top + max(0, (ctx.bottom - top - block) / 2)
    for i, pp in enumerate(ppl):
        x, w = g.col(start + i * span, span)
        cx = x + (w - d) / 2
        data = image(ctx, out, pp.get("image"), f"photo of {pp.get('name', '')}") if pp.get("image") else None
        if data:
            out.add({"kind": "image", "data": data, "x": cx, "y": y0, "w": d, "h": d, "radius": d / 2, "name": f"{pp.get('name', 'Person')} photo"})
        else:
            out.add({"kind": "rect", "shape": "ellipse", "x": cx, "y": y0, "w": d, "h": d, "fill": "background2", "name": "Photo placeholder"})
            initials = "".join(p[0] for p in str(pp.get("name", "")).split()[:2]).upper()
            ins = ctx.heading(round(d * 0.32))
            ins.lh = 1.2
            out.add(text(_p(initials), ins, cx, y0, d, d, color="text2", align="center", anchor="middle", name="Initials", decor=True))
        y = y0 + d + g.unit * 3
        out.add(text(_p(pp.get("name", "")), ns, x, y, w, ns.size * 1.4, align="center", name=f"Person {i + 1} name"))
        y += ns.size * 1.4
        info = [t for t in (pp.get("role"), pp.get("org"), pp.get("contact")) if t]
        p = [{"runs": parse(t), "bullet": None} for t in info]
        rs2 = ctx.body(ctx.sz["small"])
        rs2.space = 0
        f = fit(p, rs2, w, rs.size * 1.35 * 4, ctx.sizes("small", "caption"))
        out.add(text(p, rs2.at(f.size), x, y, w, f.height + 4, color="text2", align="center", name=f"Person {i + 1} role"))
    return out


LAYOUTS = {"exec_summary": exec_summary, "key_question": key_question, "exhibit_sidebar": exhibit_sidebar,
           "options_matrix": options_matrix, "heatmap": heatmap, "table_bars": table_bars, "segment_matrix": segment_matrix,
           "sparkline_rows": sparkline_rows, "scr": scr, "dilemma": dilemma, "feature_trio": feature_trio,
           "results_focus": results_focus, "next_steps": next_steps, "people": people}
assert all(BY_ID[k]["status"] == "built" for k in LAYOUTS) and all(c["id"] in LAYOUTS for c in CATALOG if c["status"] == "built")


def tracker(ctx, label, under=()):
    """Where the slide sits in the storyline: small plain text in the top-right margin. Not a pill (see unslop)."""
    es = ctx.eyebrow_style()
    w = text_width(str(label).upper(), es) + 2
    x = ctx.W - ctx.grid.margin["right"] - w
    h = es.size * 1.4
    y = max(6, ctx.grid.margin["top"] - h - ctx.grid.unit)
    bg = "background"
    for r in under:
        if r.get("kind") == "rect" and r.get("fill") and r["x"] <= x and r["x"] + r["w"] >= x + w and r["y"] <= y and r["y"] + r["h"] >= y + h:
            bg = r["fill"]
    return [text(_p(label), es, x, y, w, h, color=ctx.on(bg, "text2", "text"), align="right", name="Tracker")]
