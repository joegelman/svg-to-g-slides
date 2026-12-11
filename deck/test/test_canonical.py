#!/usr/bin/env python3
"""The presentation-reasoning deck object in the build flow: schema, references, machine-checkable
gates, the adapter to build.py slides, and the validation report after a build.

    python3 deck/test/test_canonical.py
"""
import copy
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT)]

from pptx import Presentation  # noqa: E402

from deck import canonical as K  # noqa: E402
from deck import theme as T  # noqa: E402
from deck.build import build  # noqa: E402

ok = 0


def check(cond, what):
    global ok
    assert cond, what
    ok += 1


PILOT = json.loads((ROOT / "deck/test/fixtures/validation-pilot.deck.json").read_text())


def gate(res, gid):
    return next(g for g in res["gates"] if g["id"].startswith(gid + " "))


# --- the skill files ship with the package
check(K.schema()["$id"] == "urn:presentation-reasoning:deck:1.0", "schema loads")
check("Operating mandate" in K.skill_text("skill") and "Framework router" in K.skill_text("reference"), "skill text")

# --- schema subset validator
check(K.validate(PILOT) == [], f"worked example is valid: {K.validate(PILOT)[:3]}")
bad = copy.deepcopy(PILOT)
bad["mode"] = "draft"
bad["slides"][1]["components"][0]["type"] = "poster"
bad["slides"][1]["colour"] = "red"
del bad["scqa"]["question"]
errs = K.validate(bad)
check(any("mode" in e and "not one of" in e for e in errs), "enum")
check(any("components[0].type" in e for e in errs), "nested enum through $ref")
check(any("unknown property colour" in e for e in errs), "additionalProperties false")
check(any("missing question" in e for e in errs), "required")
check(any("expected" in e for e in K.validate({**PILOT, "evidence": "none"})), "type")

# --- references
r = copy.deepcopy(PILOT)
r["claims"][1]["parent_id"] = "C7"
r["slides"][2]["source_ids"].append("E9")
r["slides"][3]["components"][0]["id"] = "S2c1"
r["claims"][2]["group"] = {"mode": "inductive", "order": "structure", "child_ids": ["C3"]}
refs = K.references(r)
check(any("parent C7 not found" in e for e in refs), "missing parent")
check(any("source E9 not found" in e for e in refs), "missing source")
check(any("duplicate id S2c1" in e for e in refs), "duplicate component id")
check(any("child C3 names C0" in e for e in refs), "child whose parent disagrees")
loop = copy.deepcopy(PILOT)
loop["claims"][1]["parent_id"] = "C2"
loop["claims"][2]["parent_id"] = "C1"
check(any("loops" in e for e in K.references(loop)), "parent cycle")

# --- gates on the worked example
res = K.check(PILOT)
check(res["status"] == "ready" and gate(res, "G12")["status"] == "pass", f"worked example passes what can be checked: {res['status']}")
check(all(g["status"] in ("pass", "not_verified") for g in res["gates"]), "no gate fails on the worked example")
check(not any(g["status"] == "pass" for g in res["gates"] if not g["id"].startswith("G12")), "only G12 can pass without a render")
check([h["slide"] for h in res["headlines"]] == ["S1", "S2", "S3", "S4", "S5"], "headline test skips cover and appendix")
check("provisional" in " ".join(gate(res, "G2")["findings"]), "provisional root is flagged as provisional")

# --- gates catching defects
d = copy.deepcopy(PILOT)
d["claims"][0]["group"]["child_ids"] = ["C1"]                       # single child
d["claims"][1]["parent_id"] = "C0"
d["claims"][2]["parent_id"] = "C0"
d["claims"][0]["group"]["order"] = "rank"
d["claims"][0]["group"].pop("criterion")                             # rank without criterion
res = K.check(d)
check(gate(res, "G3")["status"] == "fail", "single child fails G3")
check(gate(res, "G5")["status"] == "fail", "rank without criterion fails G5")
d = copy.deepcopy(PILOT)
d["claims"][0]["group"].update(mode="deductive", order="rank")
check(gate(K.check(d), "G4")["status"] == "fail", "deductive group out of deduction order fails G4")
d = copy.deepcopy(PILOT)
d["claims"][0]["group"].pop("class_name")
check(gate(K.check(d), "G4")["status"] == "fail", "inductive group without a class fails G4")
d = copy.deepcopy(PILOT)
d["claims"][1]["kind"], d["claims"][2]["kind"] = "action", "effect"
check(gate(K.check(d), "G4")["status"] == "fail", "actions and effects as peers fail G4")
d = copy.deepcopy(PILOT)
d["evidence"][2]["status"] = "contradicted"
res = K.check(d)
check(gate(res, "G7")["status"] == "fail" and res["status"] == "blocked", "contradicted evidence blocks")
d = copy.deepcopy(PILOT)
d["slides"][2]["components"][0].pop("evidence_ids")
d["slides"][2].pop("source_ids")
res = K.check(d)
check(res["status"] == "blocked" and "no evidence or source" in " ".join(gate(res, "G7")["findings"]), "chart without a source blocks")
d = copy.deepcopy(PILOT)
d["claims"][1]["evidence_ids"] = ["E2"]
check(gate(K.check(d), "G7")["status"] == "fail", "a supported claim resting only on a target fails G7")
check(gate(K.check(PILOT), "G7")["status"] != "fail", "a target as the comparator is fine")
d = copy.deepcopy(PILOT)
d["claims"][3]["evidence_ids"] = []
d["claims"][3]["kind"] = "finding"
check(gate(K.check(d), "G7")["status"] == "fail", "unsupported leaf finding fails G7")
d = copy.deepcopy(PILOT)
d["slides"][3]["headline"] = d["slides"][2]["headline"]
d["slides"][4]["headline"] = "Results"
g8 = gate(K.check(d), "G8")
check(g8["status"] == "fail" and any("same headline" in f for f in g8["findings"]) and any("label" in f for f in g8["findings"]), "G8 duplicates and labels")
d = copy.deepcopy(PILOT)
d["slides"][2]["components"][1]["emphasis"] = "primary"
check(gate(K.check(d), "G9")["status"] == "fail", "two primary components fail G9")
d = copy.deepcopy(PILOT)
d["contract"]["objective"] = " "
check(gate(K.check(d), "G1")["status"] == "fail", "empty objective fails G1")
d = copy.deepcopy(PILOT)
d["claims"][0]["statement"] = "Approval pilot"
check(gate(K.check(d), "G2")["status"] == "fail", "a topic as the root fails G2")

# --- adapter
spec, dev, mapping = K.adapt(PILOT)
lays = [m["layout"] for m in mapping]
check(lays == ["cover", "statement", "chart", "stats", "table", "closing", "bullets"], f"layouts {lays}")
s = spec["slides"]
check(s[2]["chart"]["data"] == [{"label": "Median, last month", "value": 6}, {"label": "Target", "value": 3}] and s[2]["chart"]["unit"] == " days", "bar data and unit")
check(s[2]["takeaway"] == "6 days against a 3-day target.", "callout → chart takeaway")
check(s[2]["source"] == ["Request log, last month, 100 requests", "Service target, current"], f"sources from evidence: {s[2]['source']}")
check(s[3]["stats"] == [{"value": "30 of 40", "label": "waiting requests lacked required information"}], "metric → stat with its denominator")
check("Denominator" in s[3]["footnote"] and s[3]["body"].startswith("Association only"), "limitation → footnote, context → body")
check(s[1]["statement"] == PILOT["slides"][1]["headline"] and s[1]["notes"].startswith("Answer first"), "opening → statement with notes")
check(s[5]["layout"] == "closing" and s[5]["cta"].startswith("Next:"), "decision → closing with the next action")
check([x["component"] for x in dev] == ["S6c1"] and "outline" in dev[0]["deviation"], "unsupported diagram is a reported deviation")
check(s[6]["bullets"][0] == {"text": "Prioritize a validation pilot", "sub": ["Cycle time misses target", "Missing information is common among waiting requests", "Pilot must test impact before rollout"]},
      "support tree as an outline in tree order")
# other component shapes
extra = copy.deepcopy(PILOT)
extra["slides"][2]["components"][0]["exhibit_type"] = "line"
extra["slides"].append({"id": "S7", "role": "explanation", "headline": "The workflow has four stages before approval", "claim_ids": [],
                        "components": [{"id": "S7c1", "type": "diagram", "purpose": "flow", "exhibit_type": "workflow",
                                        "entities": ["Review", "Submit", "Approve", "Draft"],
                                        "relationships": [{"from": "Draft", "to": "Submit", "type": "precedes"}, {"from": "Submit", "to": "Review", "type": "precedes"},
                                                          {"from": "Review", "to": "Approve", "type": "precedes"}]},
                                       {"id": "S7c2", "type": "chart", "purpose": "second exhibit", "exhibit_type": "bar", "data": [{"label": "a", "value": 1}], "evidence_ids": ["E1"]}]})
extra["slides"].append({"id": "S8", "role": "evidence", "headline": "Before and after the change differ on two counts", "claim_ids": [],
                        "components": [{"id": "S8c1", "type": "diagram", "purpose": "matched comparison", "exhibit_type": "matched comparison",
                                        "data": {"columns": [{"title": "Before", "points": ["Slow"]}, {"title": "After", "points": ["Fast"], "highlight": True}]}},
                                       {"id": "S8c2", "type": "callout", "purpose": "note", "content": "Same scope and period."}]})
spec, dev, mapping = K.adapt(extra)
lays = [m["layout"] for m in mapping]
check(lays[2] == "table" and any(x["component"] == "S2c1" and "table" in x["deviation"] for x in dev), "line chart → table, reported")
check(spec["slides"][2]["table"]["rows"] == [["Median, last month", 6], ["Target", 3]], "line chart values kept in the table")
check(lays[7] == "process" and [st["title"] for st in spec["slides"][7]["steps"]] == ["Draft", "Submit", "Review", "Approve"], "workflow → steps in edge order")
check(any(x["component"] == "S7c2" and "not shown" in x["deviation"] for x in dev) and "S7c2" in spec["slides"][7]["notes"], "a second exhibit is reported and kept in the notes")
check(lays[8] == "comparison" and spec["slides"][8]["columns"][1]["highlight"], "matched comparison → comparison")
check("Same scope" in spec["slides"][8].get("footnote", "") and any(x["component"] == "S8c2" for x in dev), "leftover callout → footnote, reported")

# --- build and the validation report
theme = T.complete({"colors": {"accent1": "#0066FF"}, "fonts": {"heading": "Inter", "body": "Inter"}}, name="Check")
spec, dev, mapping = K.adapt(PILOT)
pptx, report = build(spec, theme)
v = K.gate_report(PILOT, K.check(PILOT), report, dev, rendered=True)
check(v["status"] == "provisional" and v["render_status"] == "rendered_unverified", "deviations make the build provisional")
check(gate(v, "G11")["status"] == "pass" and gate(v, "G10")["status"] == "not_verified" and v["deviations"], "G11 from fitting, G10 lists the deviation")
prs = Presentation(io.BytesIO(pptx))
check(len(prs.slides) == 7 and any(sh.has_table for sh in prs.slides[4].shapes), "table rendered natively")
texts = ["".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame) for sl in prs.slides]
check("Source: Request log, last month, 100 requests; Service target, current" in texts[2], "sources on the chart slide")
check("Denominator is the 40 requests" in texts[3], "limitation on the metric slide")
long = copy.deepcopy(PILOT)
long["slides"][4]["components"][0]["data"]["rows"] = [[f"Metric {i} " + "with a long description " * 3, "x", "y"] for i in range(18)]
spec, dev, _ = K.adapt(long)
_, report = build(spec, theme)
v = K.gate_report(long, K.check(long), report, dev, rendered=True)
check(gate(v, "G11")["status"] == "fail" and any("rows" in f for f in gate(v, "G11")["findings"]), "an overlong table fails G11")

print(f"canonical deck: {ok} checks passed")
