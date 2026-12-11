#!/usr/bin/env python3
"""Unslop: the catalog is well formed and every detector fires on a made-up positive and stays quiet on a
negative. Examples are written here, not taken from the sources.

    python3 deck/test/test_unslop.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "cloud")]

from deck import theme as T  # noqa: E402
from deck import unslop as U  # noqa: E402
from deck.build import build  # noqa: E402
from deck.fit import Style, paragraphs  # noqa: E402

ok = 0


def check(cond, what):
    global ok
    assert cond, what
    ok += 1


def tells(found):
    return {f["tell"] for f in found}


# --- the catalog
sources, cat = U.catalog()
check(U.validate() == [], f"catalog errors {U.validate()}")
check(len(cat) >= 12 and all(t["sources"] for t in cat), "every tell has a source")
used = {s for t in cat for s in t["sources"]}
check(used == {s["id"] for s in sources}, f"every source backs a tell: {used}")
check("Formula titles" in U.prompt() and U.summary()["tells"][0]["fix"], "prompt and summary")

# --- copy
yes = U.check_text(titles=["Onboarding: the hidden bottleneck", "Prices went up — but not for everyone"],
                   texts=["Hiring isn't the problem, it's retention", "This launch plays a critical role in our year", "Two clauses—no spaces"])
check({"formula_title", "contrast_formula", "inflated_significance", "em_dash"} <= tells(yes), f"positives {tells(yes)}")
no = U.check_text(titles=["Onboarding takes nine days; the target is three", "Prices rose 4% in the West, not elsewhere"],
                  texts=["Retention fell to 81%.", "Self-serve plans grew 12%.", "We ship on 3-4 March"])
check(not no, f"negatives stay quiet {no}")

# --- deck shape
plain = [{"title": "Cover", "subtitle": "x"}] + [{"title": f"Slide {i}", "body": "Text."} for i in range(6)]
check(not U.check_spec(plain, ["cover"] + ["bullets"] * 6), "plain deck is clean")
kick = [{"title": "Cover"}] + [{"eyebrow": "Kicker", "title": f"Slide {i}", "body": "x"} for i in range(5)]
check("above_title" in tells(U.check_spec(kick, ["cover"] + ["bullets"] * 5)), "kickers on every slide")
three = [{"title": "Cover"}] + [{"title": f"S{i}", "items": [{"title": "a"}, {"title": "b"}, {"title": "c"}]} for i in range(4)]
check("forced_threes" in tells(U.check_spec(three, ["cover"] + ["cards"] * 4)), "three of everything")
mixed = [{"title": "Cover"}] + [{"title": f"S{i}", "items": [{"title": "a"}] * n} for i, n in enumerate((2, 3, 4, 5))]
check("forced_threes" not in tells(U.check_spec(mixed, ["cover"] + ["cards"] * 4)), "varied counts are fine")
nums = [{"title": "Cover"}] + [{"title": f"S{i}", "stats": [{"value": "9", "label": "x"}]} for i in range(3)] + [{"title": "T", "body": "x"}]
check("big_numbers" in tells(U.check_spec(nums, ["cover", "stats", "stats", "stats", "bullets"])), "big numbers on most slides")
boxes = [{"title": "Cover"}] + [{"title": f"S{i}", "body": "x", "aside": "Remember this"} for i in range(4)]
check("takeaway_overuse" in tells(U.check_spec(boxes, ["cover"] + ["bullets"] * 4)), "takeaway boxes")
three_line = [{"title": "Cover"}, {"eyebrow": "Context", "title": "Churn rose in Q3", "lead": "Churn rose in every segment in Q3", "body": "x"}]
f = U.check_spec(three_line, ["cover", "bullets"])
check("extra_subtitles" in tells(f) and any("repeats the title" in x["detail"] for x in f), "pre-title, title, post-title and restatement")
pics = [{"title": "Cover"}] + [{"title": f"S{i}", "image": "photo", "body": "x"} for i in range(4)]
check("image_heavy" in tells(U.check_spec(pics, ["cover"] + ["text_image"] * 4)), "image-heavy")

# --- geometry
st = Style("Inter", 400, 18, lh=1.2)
t1 = {"kind": "text", "paras": paragraphs("Quarterly revenue by region"), "style": st, "x": 40, "y": 100, "w": 400, "h": 30, "name": "A"}
t2 = dict(t1, y=110, name="B")
t3 = dict(t1, y=160, name="C")
check(tells(U.check_elements(2, [t1, t2], 720, 405)) == {"overlapping_text"}, "overlap found")
check(not U.check_elements(2, [t1, t3], 720, 405), "stacked text is fine")
check("overlapping_text" in tells(U.check_elements(2, [dict(t1, y=395)], 720, 405)), "off the slide")
title = dict(t1, y=60, placeholder="title", name="Title")
pill = {"kind": "rect", "x": 40, "y": 28, "w": 80, "h": 20, "radius": 10, "fill": "accent1"}
label = {"kind": "text", "paras": paragraphs("NEW"), "style": Style("Inter", 600, 10, lh=1.2), "x": 40, "y": 28, "w": 80, "h": 20, "anchor": "middle", "align": "center", "name": "Pill"}
check("above_title" in tells(U.check_elements(2, [title, pill, label], 720, 405)), "pill above the title")
card = {"kind": "rect", "x": 40, "y": 150, "w": 200, "h": 120, "radius": 8, "fill": "background2", "name": "Card"}
edge = {"kind": "rect", "x": 40, "y": 150, "w": 4, "h": 120, "fill": "accent1"}
check("accent_edge" in tells(U.check_elements(2, [card, edge], 720, 405)), "colored left edge")
check(not U.check_elements(2, [card, dict(edge, x=300)], 720, 405), "a bar away from the card is fine")

# --- in the build report, and the builder's own layouts stay clean
theme = T.complete({"colors": {"accent1": "#0066FF"}, "fonts": {"heading": "Inter", "body": "Inter"}}, name="t")
_, rep = build({"slides": [{"title": "Cover"}, {"title": "Pricing: what we learned", "body": "Usage plans grew 12%."},
                           {"quote": "We shipped it in a week.", "by": "A customer"}]}, theme)
check("formula_title" in tells(rep["unslop"]) and "overlapping_text" not in tells(rep["unslop"]), f"build report {rep['unslop']}")
check(rep["unslop"] == U.merge(rep["unslop"]) or all("slides" in g for g in rep["unslop"]), "merged per tell")

# --- Dec 11 review: what the slide shows, not just what the copy says
check("contrast_formula" in tells(U.check_text(titles=["Site visitors convert in the web uploader, not at the store"])), "X, not Y")
check("intensifiers" in tells(U.check_text(["Denmark recorded no store clicks at all."])), "at all")
check("intensifiers" in tells(U.check_text(titles=["Only the first-run card reaches new installs"])), "only the")
check(not U.check_text(titles=["Installs grew 18% in November"]), "a plain claim is clean")
big_q = dict(t1, y=120, h=80, name="Question", style=Style("Inter", 600, 41, lh=1.1))
title27 = dict(title, style=Style("Inter", 600, 27, lh=1.1))
check("undue_scale" in tells(U.check_elements(2, [title27, big_q], 720, 405, kind="key_question")), "41 pt question under a 27 pt title")
check(not U.check_elements(2, [title27, big_q], 720, 405, kind="stats"), "big-number layouts have their own tell")
check(not U.check_elements(2, [title27, dict(big_q, decor=True)], 720, 405, kind="people"), "decoration (initials) is exempt")
trk = {"kind": "text", "paras": paragraphs("Summary"), "style": Style("Inter", 700, 12, lh=1.2), "x": 600, "y": 10, "w": 80, "h": 16, "name": "Tracker"}
check(U.labels_above_title([title, trk, t3]) == ["Tracker"], "a tracker sits above the title")
check(tells(U.check_labels({n: ["Tracker"] for n in range(1, 7)}, list(range(1, 7)))) == {"above_title"}, "a tracker on every slide")
check(not U.check_labels({1: ["Tracker"], 5: ["Tracker"]}, list(range(1, 11))), "one per section in a ten-slide deck is fine")
th12 = T.complete({"fonts": {"heading": "Inter", "body": "Inter"}}, name="t")
six = [{"title": f"Slide {i} makes a claim", "body": "Body.", "tracker": f"Part {i}"} for i in range(6)]
_, rep = build({"slides": [{"title": "Cover"}] + six}, th12)
check("above_title" in tells(rep["unslop"]), "the build reports trackers drawn on every slide")
same = [{"title": f"Slide {i} makes a claim", "body": "Body.", "tracker": "Findings"} for i in range(6)]
pptx, rep = build({"slides": [{"title": "Cover"}] + same}, th12)
import io, re, zipfile  # noqa: E402
z = zipfile.ZipFile(io.BytesIO(pptx))
shown = [n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n) and 'name="Tracker"' in z.read(n).decode()]
check(len(shown) == 1 and "above_title" not in tells(rep["unslop"]), f"a tracker only on a section's first slide: {shown}")
check(all(">Findings<" in z.read(n).decode() for n in shown), "tracker text as typed, not capitals")

print(f"unslop: {ok} checks passed")
