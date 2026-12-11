"""Unslop: the tells that make a deck read as machine-made, each with its sources, a check and a fix.

The catalog is data (tells.json, sources.json) so it grows as sources come in: add the source, then add a tell
or add the source's id to a tell it confirms. Detector kinds are the functions below; a new kind needs code.

Three entry points:
  check_spec(slides, kinds)        deck-level and text checks on the build spec (before or after layout)
  check_elements(n, els, W, H)     geometry checks on one laid-out slide (overlap, off-slide, pills, colored edges)
  check_text(texts, titles)        pattern and phrase checks on loose copy
"""
import json
import re
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).parent
FRAME = ("cover", "section", "closing")          # slides the share checks ignore
SKIP_KEYS = {"layout", "variant", "icon", "image", "grid", "notes", "source", "sources", "footnote", "number", "highlight",
             "focus", "current", "unit", "thresholds", "series", "values", "data", "span", "x_labels", "contact", "meta"}
ITEM_FIELDS = ("items", "stats", "steps", "columns", "findings", "options", "groups", "context", "cards")
KINDS = ("field_share", "fields_all", "restatement", "count_share", "layout_share", "pattern", "phrases", "geometry")
CHECKS = ("text_overlap", "off_slide", "pill_label", "accent_edge", "label_above_title", "type_over_title")
BIG_NUMBER_LAYOUTS = ("stats", "dilemma", "results_focus")   # big numbers have their own tell (big_numbers)
LOUD_OK = FRAME + ("statement", "quote") + BIG_NUMBER_LAYOUTS
STOP = set("a an the and or of to in on for with by at from is are was were be it its this that these those as than "
           "our your their we you they not but".split())


@lru_cache(maxsize=1)
def catalog():
    sources = json.loads((HERE / "sources.json").read_text())
    tells = json.loads((HERE / "tells.json").read_text())
    return sources, tells


def validate():
    """Errors in the catalog files; [] when it's well formed."""
    sources, tells = catalog()
    errs, sids, tids = [], set(), set()
    for s in sources:
        for k in ("id", "title", "kind", "added", "findings"):
            if not s.get(k):
                errs.append(f"source {s.get('id', '?')}: missing {k}")
        if s.get("id") in sids:
            errs.append(f"source {s['id']}: duplicate id")
        sids.add(s.get("id"))
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(s.get("added", ""))):
            errs.append(f"source {s.get('id')}: added must be YYYY-MM-DD")
    for t in tells:
        tid = t.get("id", "?")
        for k in ("id", "name", "category", "tell", "fix", "detect", "sources"):
            if not t.get(k):
                errs.append(f"tell {tid}: missing {k}")
        if tid in tids:
            errs.append(f"tell {tid}: duplicate id")
        tids.add(tid)
        for sid in t.get("sources") or []:
            if sid not in sids:
                errs.append(f"tell {tid}: unknown source {sid}")
        for d in t.get("detect") or []:
            if d.get("kind") not in KINDS:
                errs.append(f"tell {tid}: unknown detector kind {d.get('kind')}")
            if d.get("kind") == "geometry" and d.get("check") not in CHECKS:
                errs.append(f"tell {tid}: unknown geometry check {d.get('check')}")
            for name, rx in (d.get("patterns") or {}).items():
                try:
                    re.compile(rx)
                except re.error as e:
                    errs.append(f"tell {tid}: pattern {name!r} doesn't compile ({e})")
        if t.get("severity", "note") not in ("note", "warn"):
            errs.append(f"tell {tid}: severity is note or warn")
    return errs


def _tells_with(kind, check=None):
    for t in catalog()[1]:
        for d in t["detect"]:
            if d["kind"] == kind and (check is None or d.get("check") == check):
                yield t, d


def _finding(t, detail, slides=()):
    return {"tell": t["id"], "name": t["name"], "severity": t.get("severity", "note"), "slides": list(slides),
            "detail": detail, "fix": t["fix"], "sources": t["sources"]}


# ---------------------------------------------------------------- text

def strings(obj, key=None):
    """Every display string in a slide (or a part of one), with the key it sits under."""
    if isinstance(obj, str):
        if key not in SKIP_KEYS and not obj.startswith(("data:", "http://", "https://")):
            yield key, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in SKIP_KEYS:
                yield from strings(v, k)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from strings(v, key)


def _words(s):
    return {w for w in re.findall(r"[a-z0-9']+", s.lower()) if len(w) > 2 and w not in STOP}


def _match_text(t, d, texts, titles, slide_of=None):
    """Pattern and phrase matches over (texts, titles); returns findings."""
    out = []
    pool = titles if d.get("where") == "titles" else texts
    if d["kind"] == "pattern":
        for name, rx in d["patterns"].items():
            r = re.compile(rx, re.I)
            hits = [(i, s) for i, s in pool if r.search(s)]
            if hits:
                out.append(_finding(t, f"{name}: " + "; ".join(f"“{_clip(s)}”" for _, s in hits[:4]) +
                                    (f" (+{len(hits) - 4} more)" if len(hits) > 4 else ""), sorted({i for i, _ in hits if i})))
    elif d["kind"] == "phrases":
        for ph in d["phrases"]:
            r = re.compile(r"\b" + re.escape(ph) + r"\b", re.I)
            hits = [(i, s) for i, s in pool if r.search(s)]
            if hits:
                out.append(_finding(t, f"“{ph}” in " + "; ".join(f"“{_clip(s)}”" for _, s in hits[:3]), sorted({i for i, _ in hits if i})))
    return out


def _clip(s, n=70):
    s = re.sub(r"\s+", " ", re.sub(r"\*\*", "", s)).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def check_text(texts=(), titles=()):
    """Copy checks on loose strings: titles get the title patterns too."""
    texts = [(None, s) for s in texts] + [(None, s) for s in titles]
    titles = [(None, s) for s in titles]
    out = []
    for kind in ("pattern", "phrases"):
        for t, d in _tells_with(kind):
            out += _match_text(t, d, texts, titles)
    return out


# ---------------------------------------------------------------- deck spec

def check_spec(slides, kinds=None):
    """Tells visible in the content and layout choice. slides: build-spec slide dicts; kinds: their layouts."""
    kinds = kinds or [s.get("layout") or "" for s in slides]
    content = [(i + 1, s, k) for i, (s, k) in enumerate(zip(slides, kinds)) if k not in FRAME]
    texts = [(i + 1, txt) for i, s in enumerate(slides) for _, txt in strings(s)]
    titles = [(i + 1, s["title"]) for i, s in enumerate(slides) if isinstance(s.get("title"), str)]
    out = []
    for t in catalog()[1]:
        for d in t["detect"]:
            k = d["kind"]
            if k in ("pattern", "phrases"):
                out += _match_text(t, d, texts, titles)
            elif k == "field_share" and len(content) >= d.get("min_slides", 4):
                hit = [n for n, s, _ in content if any(s.get(f) for f in d["fields"])]
                if len(hit) / len(content) > d["max_share"]:
                    out.append(_finding(t, f"{len(hit)} of {len(content)} content slides have {' / '.join(d['fields'])} "
                                           f"(more than {d['max_share']:.0%}).", hit))
            elif k == "layout_share" and len(content) >= d.get("min_slides", 4):
                hit = [n for n, _, kind in content if kind in d["layouts"]]
                if len(hit) / len(content) > d["max_share"]:
                    out.append(_finding(t, f"{len(hit)} of {len(content)} content slides use {', '.join(sorted({kinds[n - 1] for n in hit}))} "
                                           f"(more than {d['max_share']:.0%}).", hit))
            elif k == "count_share":
                multi = [(n, max(len(s.get(f) or []) for f in ITEM_FIELDS)) for n, s, _ in content
                         if any(isinstance(s.get(f), list) and len(s[f]) > 1 for f in ITEM_FIELDS)]
                hit = [n for n, c in multi if c == d["count"]]
                if len(hit) >= d.get("min_slides", 3) and len(hit) / max(1, len(multi)) > d["max_share"]:
                    out.append(_finding(t, f"{len(hit)} of {len(multi)} slides with parallel items have exactly {d['count']}.", hit))
            elif k == "fields_all":
                hit = [n for n, s, _ in content if all(s.get(f) for f in d["fields"])]
                if hit:
                    out.append(_finding(t, f"{' + '.join(d['fields'])} all on one slide.", hit))
            elif k == "restatement":
                for n, s, _ in [(i + 1, s, k2) for i, (s, k2) in enumerate(zip(slides, kinds))]:
                    tw = _words(s.get("title") or "") if isinstance(s.get("title"), str) else set()
                    for f in d["fields"]:
                        v = s.get(f)
                        if tw and isinstance(v, str) and len(tw & _words(v)) / len(tw) >= d["min_overlap"]:
                            out.append(_finding(t, f"the {f} repeats the title: “{_clip(v)}”", [n]))
    return out


# ---------------------------------------------------------------- geometry

def _ink(el):
    """Where the text of a text element actually sits: (x0, y0, x1, y1)."""
    from ..fit import measure, text_width
    st, paras = el["style"], el.get("paras") or []
    if not paras:
        return None
    h, _ = measure(paras, st, el["w"])
    lw = max((text_width("".join(r[0] for r in p["runs"]), st) for p in paras), default=0)
    w = min(el["w"], lw + 1)
    x = el["x"] + {"left": 0, "center": (el["w"] - w) / 2, "right": el["w"] - w}.get(el.get("align", "left"), 0)
    y = el["y"] + {"top": 0, "middle": (el["h"] - h) / 2, "bottom": el["h"] - h}.get(el.get("anchor", "top"), 0)
    return x, y, x + w, y + h


def _overlap(a, b, tol=2.0):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def labels_above_title(els):
    """Names of the text elements drawn above the title: what the slide shows, whatever the copy said."""
    title = next((e for e in els if e.get("kind") == "text" and e.get("placeholder") == "title"), None)
    if not title:
        return []
    return [e.get("name") or "label" for e in els if e.get("kind") == "text" and e is not title and not e.get("decor")
            and e["y"] + e["h"] <= title["y"] + 2 and (e.get("name") or "") != "Logo"]


def check_labels(hits, content):
    """Deck-level: a label above the title (tracker, eyebrow, kicker) on more than a quarter of the content slides.
    hits: {slide number: [label names]}; content: the content slide numbers."""
    t = next(t for t in catalog()[1] if t["id"] == "above_title")
    shown = sorted(n for n, names in hits.items() if names and n in content)
    if len(content) >= 4 and len(shown) / len(content) > 0.25:
        kinds = sorted({nm for n in shown for nm in hits[n]})
        return [_finding(t, f"{len(shown)} of {len(content)} content slides show {' / '.join(kinds)} above the title "
                            f"(more than 25%). A tracker belongs on the first slide of a section, and only in a long deck.", shown)]
    return []


def check_elements(n, els, W, H, kind=None):
    """Geometry tells on one laid-out slide (as drawn: sizes and positions after layout)."""
    texts = []
    for e in els:
        if e.get("kind") == "text" and not e.get("decor"):
            try:
                box = _ink(e)
            except Exception:  # noqa: BLE001 - a check must never sink a build
                box = None
            if box:
                texts.append((e, box))
    rects = [e for e in els if e.get("kind") == "rect"]
    title = next((b for e, b in texts if e.get("placeholder") == "title"), None)
    out = []
    for t, d in _tells_with("geometry"):
        c = d["check"]
        if c == "text_overlap":
            pairs = [(a[0].get("name") or "text", b[0].get("name") or "text") for i, a in enumerate(texts)
                     for b in texts[i + 1:] if _overlap(a[1], b[1])]
            for a, b in pairs[:4]:
                out.append(_finding(t, f"slide {n}: “{a}” runs into “{b}”.", [n]))
        elif c == "off_slide":
            for e, (x0, y0, x1, y1) in texts:
                if x0 < -1 or y0 < -1 or x1 > W + 1 or y1 > H + 1:
                    out.append(_finding(t, f"slide {n}: “{e.get('name') or 'text'}” runs off the slide.", [n]))
        elif c == "pill_label" and title:
            for r in rects:
                pill = r.get("radius", 0) >= min(r["w"], r["h"]) / 2 - 1 and r["h"] <= 32
                if pill and r["y"] + r["h"] <= title[1] + 6 and any(
                        _overlap((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]), b, 0) and e.get("placeholder") != "title"
                        for e, b in texts):
                    out.append(_finding(t, f"slide {n}: a pill label above the title.", [n]))
        elif c == "accent_edge":
            for a in rects:
                if min(a["w"], a["h"]) > 8:
                    continue
                for b in rects:
                    if b is a or min(b["w"], b["h"]) <= 8:
                        continue
                    left = abs(a["x"] - b["x"]) <= 1.5 and a["w"] <= 8 and a["h"] >= 0.6 * b["h"] and b["y"] - 1 <= a["y"] <= b["y"] + b["h"]
                    top = abs(a["y"] - b["y"]) <= 1.5 and a["h"] <= 8 and a["w"] >= 0.6 * b["w"] and b["x"] - 1 <= a["x"] <= b["x"] + b["w"]
                    if left or top:
                        out.append(_finding(t, f"slide {n}: “{b.get('name') or 'box'}” has a colored {'left' if left else 'top'} edge.", [n]))
                        break
        elif c == "type_over_title" and kind not in LOUD_OK:
            tel = next((e for e in els if e.get("kind") == "text" and e.get("placeholder") == "title"), None)
            if tel:
                ts = tel["style"].size
                loud = {}
                for e in els:
                    if e.get("kind") == "text" and e is not tel and not e.get("decor") and e["style"].size > ts + 0.5:
                        loud.setdefault(e.get("name") or "text", e["style"].size)
                if loud:
                    out.append(_finding(t, f"slide {n}: " + ", ".join(f"“{k}” at {v:g} pt" for k, v in list(loud.items())[:3]) +
                                           f" against a {ts:g} pt title.", [n]))
    return out


# ---------------------------------------------------------------- reporting

def merge(findings):
    """One line per tell, slides combined, warnings first."""
    by = {}
    for f in findings:
        g = by.setdefault(f["tell"], {**f, "details": [], "slides": set()})
        g["details"].append(f["detail"])
        g["slides"] |= set(f["slides"])
    out = sorted(by.values(), key=lambda g: (g["severity"] != "warn", g["tell"]))
    for g in out:
        g["slides"] = sorted(g["slides"])
        g["detail"] = " ".join(g.pop("details")[:4])
    return out


def lines(findings):
    return [f"{g['name']} ({'slides ' + ', '.join(map(str, g['slides'])) if g['slides'] else 'deck'}): {g['detail']} Fix: {g['fix']}"
            for g in merge(findings)]


def prompt():
    """The catalog as rules for whoever writes the deck."""
    _, tells = catalog()
    return ("Tells that make a deck read as machine-made. Avoid them while writing; build_deck and check_deck report them.\n" +
            "\n".join(f"- {t['name']}: {t['tell']} Instead: {t['fix']}" for t in tells))


def summary():
    sources, tells = catalog()
    return {"sources": sources, "tells": [{k: t[k] for k in ("id", "name", "category", "tell", "fix", "sources")} for t in tells]}
