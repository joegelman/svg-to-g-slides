"""The presentation-reasoning skill's deck object (skill/presentation-reasoning/deck.schema.json) in the build flow.

    check(doc)                 → schema, references and the gates a machine can check
    adapt(doc)                 → build.py slides + deviations (what this renderer shows differently or can't show)
    gate_report(doc, report)   → the skill's validation object after a build (G11 render, G12 output)

The reasoning (contract, SCQA, pyramid, narrative) is the model's job, following SKILL.md. This module
checks what can be checked mechanically and keeps the renderer honest: every component is either shown
or listed as a deviation with its id. Nothing is dropped silently, and no content is invented.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

SKILL_DIR = Path(__file__).parent / "skill" / "presentation-reasoning"
GATES = {
    "G1": "Contract", "G2": "Root", "G3": "Vertical", "G4": "Horizontal", "G5": "Order", "G6": "Coverage",
    "G7": "Evidence", "G8": "Narrative", "G9": "Slide", "G10": "Visual", "G11": "Render", "G12": "Output",
}
NAV_ROLES = {"cover", "section", "appendix", "reference"}
QUANT = {"chart", "metric", "table"}
BAR_EXHIBITS = re.compile(r"\b(bar|column|dot|lollipop)\b", re.I)
PROCESS_EXHIBITS = re.compile(r"\b(process|workflow|sequence|steps?|pipeline|procedure)\b", re.I)
COMPARE_EXHIBITS = re.compile(r"\b(comparison|matched|before.?after|current.?vs|versus|vs\.?)\b", re.I)


@lru_cache(maxsize=1)
def schema():
    return json.loads((SKILL_DIR / "deck.schema.json").read_text())


def skill_text(part="skill"):
    files = {"skill": "SKILL.md", "reference": "REFERENCE.md", "schema": "deck.schema.json"}
    return (SKILL_DIR / files[part]).read_text()


# ---------------------------------------------------------------- schema (the subset deck.schema.json uses)

def _type_ok(v, t):
    return {"object": isinstance(v, dict), "array": isinstance(v, list), "string": isinstance(v, str),
            "number": isinstance(v, (int, float)) and not isinstance(v, bool),
            "integer": isinstance(v, int) and not isinstance(v, bool), "boolean": isinstance(v, bool),
            "null": v is None}.get(t, True)


def validate(doc, node=None, path="$", errors=None, root=None):
    """JSON Schema 2020-12 subset: $ref, type, const, enum, required, properties, additionalProperties,
    items, minLength, minimum. Returns a list of "path: problem" strings."""
    root = root or schema()
    node = root if node is None else node
    errors = [] if errors is None else errors
    if "$ref" in node:
        ref = node["$ref"].split("/")[-1]
        return validate(doc, root["$defs"][ref], path, errors, root)
    t = node.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_type_ok(doc, x) for x in types):
            errors.append(f"{path}: expected {' or '.join(types)}")
            return errors
    if "const" in node and doc != node["const"]:
        errors.append(f"{path}: must be {node['const']!r}")
    if "enum" in node and doc not in node["enum"]:
        errors.append(f"{path}: {doc!r} is not one of {node['enum']}")
    if isinstance(doc, str) and len(doc) < node.get("minLength", 0):
        errors.append(f"{path}: empty")
    if isinstance(doc, (int, float)) and "minimum" in node and doc < node["minimum"]:
        errors.append(f"{path}: below {node['minimum']}")
    if isinstance(doc, dict):
        for k in node.get("required", []):
            if k not in doc:
                errors.append(f"{path}: missing {k}")
        props = node.get("properties", {})
        for k, v in doc.items():
            if k in props:
                validate(v, props[k], f"{path}.{k}", errors, root)
            elif node.get("additionalProperties") is False:
                errors.append(f"{path}: unknown property {k}")
    if isinstance(doc, list) and "items" in node:
        for i, v in enumerate(doc):
            validate(v, node["items"], f"{path}[{i}]", errors, root)
    return errors


# ---------------------------------------------------------------- references and gates

def _index(doc):
    ev = {e.get("id"): e for e in doc.get("evidence") or [] if isinstance(e, dict)}
    cl = {c.get("id"): c for c in doc.get("claims") or [] if isinstance(c, dict)}
    se = {s.get("id"): s for s in doc.get("sections") or [] if isinstance(s, dict)}
    sl = {s.get("id"): s for s in doc.get("slides") or [] if isinstance(s, dict)}
    return ev, cl, se, sl


def references(doc):
    """Every id unique and every cross-reference resolving (G12)."""
    errs = []
    ev, cl, se, sl = _index(doc)
    for name in ("evidence", "claims", "sections", "slides"):
        ids = [x.get("id") for x in doc.get(name) or [] if isinstance(x, dict)]
        for d in sorted({i for i in ids if ids.count(i) > 1}):
            errs.append(f"{name}: duplicate id {d}")
    comp_ids = []
    if doc.get("root_claim_id") not in cl:
        errs.append(f"root_claim_id {doc.get('root_claim_id')} is not a claim")
    for c in cl.values():
        pid = c.get("parent_id")
        if pid is None and c.get("id") != doc.get("root_claim_id"):
            errs.append(f"claim {c.get('id')}: no parent but not the root")
        if pid is not None and pid not in cl:
            errs.append(f"claim {c.get('id')}: parent {pid} not found")
        for e in c.get("evidence_ids") or []:
            if e not in ev:
                errs.append(f"claim {c.get('id')}: evidence {e} not found")
        for ch in ((c.get("group") or {}).get("child_ids") or []):
            if ch not in cl:
                errs.append(f"claim {c.get('id')}: child {ch} not found")
            elif cl[ch].get("parent_id") != c.get("id"):
                errs.append(f"claim {c.get('id')}: child {ch} names {cl[ch].get('parent_id')} as its parent")
    # cycles in the parent chain
    for cid in cl:
        seen, cur = set(), cid
        while cur is not None and cur in cl:
            if cur in seen:
                errs.append(f"claim {cid}: parent chain loops")
                break
            seen.add(cur)
            cur = cl[cur].get("parent_id")
    for s in se.values():
        for c in s.get("claim_ids") or []:
            if c not in cl:
                errs.append(f"section {s.get('id')}: claim {c} not found")
        for x in s.get("slide_ids") or []:
            if x not in sl:
                errs.append(f"section {s.get('id')}: slide {x} not found")
    for s in sl.values():
        if s.get("section_id") is not None and s.get("section_id") not in se:
            errs.append(f"slide {s.get('id')}: section {s.get('section_id')} not found")
        for c in s.get("claim_ids") or []:
            if c not in cl:
                errs.append(f"slide {s.get('id')}: claim {c} not found")
        for e in s.get("source_ids") or []:
            if e not in ev:
                errs.append(f"slide {s.get('id')}: source {e} not found")
        for comp in s.get("components") or []:
            comp_ids.append(comp.get("id"))
            for e in comp.get("evidence_ids") or []:
                if e not in ev:
                    errs.append(f"slide {s.get('id')} component {comp.get('id')}: evidence {e} not found")
    for d in sorted({i for i in comp_ids if comp_ids.count(i) > 1 and i}):
        errs.append(f"components: duplicate id {d}")
    return errs


def _gate(gid, status, findings=(), affected=(), repair=None):
    g = {"id": f"{gid} {GATES[gid]}", "status": status, "findings": list(findings)}
    if affected:
        g["affected_ids"] = sorted(set(affected))
    if repair:
        g["repair"] = repair
    return g


def headlines(doc):
    """The headline-only test's input: substantive headlines in presentation order."""
    return [{"slide": s.get("id"), "role": s.get("role"), "headline": s.get("headline", "")}
            for s in doc.get("slides") or [] if isinstance(s, dict) and s.get("role") not in NAV_ROLES]


def check(doc):
    """Machine-checkable gates. A gate a machine can't judge is not_verified, never pass."""
    gates = []
    errs = validate(doc)
    ref = references(doc) if isinstance(doc, dict) and not any(e.endswith("expected object") for e in errs[:1]) else []
    ev, cl, se, sl = _index(doc) if isinstance(doc, dict) else ({}, {}, {}, {})
    # G1 contract
    con = doc.get("contract") or {}
    miss = [k for k in ("subject", "audience", "objective") if not str(con.get(k, "")).strip()]
    gates.append(_gate("G1", "fail" if miss else "not_verified", [f"contract.{k} is empty" for k in miss],
                       repair="Reframe the contract and SCQA." if miss else None))
    # G2 root
    root = cl.get(doc.get("root_claim_id"))
    f2, a2 = [], []
    if not root:
        f2.append("No root claim.")
    else:
        st = root.get("statement", "").strip()
        if len(st.split()) < 4:
            f2.append(f"Root claim '{st}' reads as a topic, not a proposition.")
        if root.get("status") in ("proposed", "provisional", "unresolved"):
            f2.append(f"Root claim status is {root['status']}: present it as provisional, not established.")
        a2.append(root.get("id"))
        scqa = doc.get("scqa") or {}
        if scqa.get("answer") and st and scqa["answer"].strip().rstrip(".").lower() != st.rstrip(".").lower():
            f2.append("scqa.answer and the root claim differ; check they say the same thing.")
    gates.append(_gate("G2", "fail" if (not root or any("topic" in f for f in f2)) else "not_verified", f2, a2))
    # G3 vertical, G4 horizontal, G5 order, G6 coverage: structure only
    f3, a3, f4, a4, f5, a5, f6, a6 = [], [], [], [], [], [], [], []
    for c in cl.values():
        g = c.get("group")
        if not g:
            continue
        kids = g.get("child_ids") or []
        if len(kids) == 1:
            f3.append(f"Claim {c['id']} has a single child: merge it or find the missing siblings.")
            a3.append(c["id"])
        if g.get("mode") == "deductive" and g.get("order") != "deduction":
            f4.append(f"Claim {c['id']}: a deductive group must be in deduction order.")
            a4.append(c["id"])
        if g.get("mode") == "inductive" and g.get("order") == "deduction":
            f4.append(f"Claim {c['id']}: an inductive group can't use deduction order.")
            a4.append(c["id"])
        if g.get("mode") == "inductive" and not g.get("class_name"):
            f4.append(f"Claim {c['id']}: inductive group without a class_name (the precise plural class).")
            a4.append(c["id"])
        if g.get("order") == "rank" and not g.get("criterion"):
            f5.append(f"Claim {c['id']}: ranked group without a criterion.")
            a5.append(c["id"])
        if g.get("order") == "structure" and not g.get("scope"):
            f6.append(f"Claim {c['id']}: structural partition without a scope, so MECE can't be judged.")
            a6.append(c["id"])
        kinds = {cl[k].get("kind") for k in kids if k in cl}
        if len(kinds & {"action", "effect", "finding"}) > 1 or ({"action", "effect"} <= kinds):
            f4.append(f"Claim {c['id']}: children mix {', '.join(sorted(kinds))}; causes, actions and effects aren't peers.")
            a4.append(c["id"])
    gates.append(_gate("G3", "fail" if f3 else "not_verified", f3, a3))
    gates.append(_gate("G4", "fail" if f4 else "not_verified", f4, a4))
    gates.append(_gate("G5", "fail" if f5 else "not_verified", f5, a5))
    gates.append(_gate("G6", "not_verified", f6, a6))
    # G7 evidence
    f7, a7 = [], []
    parents = {c.get("parent_id") for c in cl.values()}
    for c in cl.values():
        leaf = c.get("id") not in parents and not (c.get("group") or {}).get("child_ids")
        if leaf and not c.get("evidence_ids") and c.get("status") not in ("proposed", "unresolved", "provisional") \
                and c.get("kind") not in ("action", "context", "condition"):
            f7.append(f"Claim {c['id']} has no evidence and isn't marked proposed, provisional or unresolved.")
            a7.append(c["id"])
        for e in c.get("evidence_ids") or []:
            if ev.get(e, {}).get("status") == "contradicted":
                f7.append(f"Claim {c['id']} cites contradicted evidence {e}.")
                a7 += [c["id"], e]
        kinds = [ev.get(e, {}).get("kind") for e in c.get("evidence_ids") or [] if e in ev]
        if kinds and c.get("status") == "supported" and all(k in ("hypothesis", "target") for k in kinds):
            # A target as the comparator is fine; a claim resting only on targets or hypotheses isn't established.
            f7.append(f"Claim {c['id']} is marked supported but rests only on {' and '.join(sorted(set(kinds)))} evidence.")
            a7 += [c["id"], *c["evidence_ids"]]
    for s in sl.values():
        for comp in s.get("components") or []:
            if comp.get("type") in QUANT and not (comp.get("evidence_ids") or s.get("source_ids")):
                f7.append(f"Slide {s.get('id')}: {comp.get('type')} {comp.get('id')} has no evidence or source.")
                a7 += [s.get("id"), comp.get("id")]
    gates.append(_gate("G7", "fail" if f7 else "not_verified", f7, a7,
                       "Correct, qualify, remove, or mark unresolved." if f7 else None))
    # G8 narrative
    hl = headlines(doc)
    f8, a8 = [], []
    seen = {}
    for h in hl:
        k = re.sub(r"\W+", " ", h["headline"].lower()).strip()
        if k in seen:
            f8.append(f"Slides {seen[k]} and {h['slide']} have the same headline.")
            a8 += [seen[k], h["slide"]]
        seen.setdefault(k, h["slide"])
        if len(h["headline"].split()) < 3 and h["role"] not in ("close",):
            f8.append(f"Slide {h['slide']}: '{h['headline']}' reads as a label, not an assertion.")
            a8.append(h["slide"])
    gates.append(_gate("G8", "fail" if f8 else "not_verified", f8 + ["Read the headlines in order: they must argue the answer alone."], a8))
    # G9 slide
    f9, a9 = [], []
    for s in sl.values():
        prim = [c for c in s.get("components") or [] if c.get("emphasis") == "primary"]
        if len(prim) > 1:
            f9.append(f"Slide {s.get('id')} has {len(prim)} primary components: one primary job per slide.")
            a9.append(s.get("id"))
        if not (s.get("components") or []) and s.get("role") not in NAV_ROLES | {"opening", "key_line", "close", "decision"}:
            f9.append(f"Slide {s.get('id')} ({s.get('role')}) has no components to support its headline.")
            a9.append(s.get("id"))
    gates.append(_gate("G9", "fail" if f9 else "not_verified", f9, a9))
    gates.append(_gate("G10", "not_verified", []))
    gates.append(_gate("G11", "not_verified", ["Not rendered yet."]))
    f12 = errs + ref
    gates.append(_gate("G12", "fail" if f12 else "pass", f12[:40], repair="Repair serialization or references." if f12 else None))
    blocked = bool(f12) or not root or bool(f7 and any("contradicted" in f or "no evidence or source" in f for f in f7))
    failing = any(g["status"] == "fail" for g in gates)
    return {"status": "blocked" if blocked else "provisional" if failing else "ready", "gates": gates,
            "headlines": hl, "schema_errors": len(errs), "reference_errors": len(ref)}


# ---------------------------------------------------------------- adapter: canonical slides → build.py slides

def _text_of(comp):
    c = comp.get("content")
    if isinstance(c, str):
        return c.strip()
    d = comp.get("data")
    if isinstance(d, dict) and isinstance(d.get("text"), str):
        return d["text"].strip()
    return ""


def _is_list(text):
    ls = [l for l in text.split("\n") if l.strip()]
    return len(ls) > 1 and all(re.match(r"^\s*[-•*]\s+", l) for l in ls)


def _lines(text):
    """'- a\\n- b' → bullets; plain lines → paragraphs."""
    ls = [l.rstrip() for l in text.split("\n") if l.strip()]
    if ls and all(re.match(r"^\s*[-•*]\s+", l) for l in ls):
        out = []
        for l in ls:
            lvl = 1 if re.match(r"^\s{2,}[-•*]", l) else 0
            item = re.sub(r"^\s*[-•*]\s+", "", l)
            if lvl and out and isinstance(out[-1], dict):
                out[-1].setdefault("sub", []).append(item)
            elif lvl and out:
                out[-1] = {"text": out[-1], "sub": [item]}
            else:
                out.append(item)
        return out
    return "\n".join(ls)


def _rows(data):
    """Chart data: [{label, value}] or [{<x>, <y>}] or {labels, values}."""
    if isinstance(data, dict) and isinstance(data.get("labels"), list) and isinstance(data.get("values"), list):
        return [{"label": str(l), "value": v} for l, v in zip(data["labels"], data["values"]) if isinstance(v, (int, float))]
    rows = []
    for d in data if isinstance(data, list) else []:
        if not isinstance(d, dict):
            continue
        label = d.get("label", d.get("name", d.get("category", d.get("x"))))
        value = d.get("value", d.get("y"))
        if isinstance(value, (int, float)) and label is not None:
            rows.append({"label": str(label), "value": value})
    return rows


def _table(data):
    if isinstance(data, dict) and isinstance(data.get("rows"), list):
        return {"columns": data.get("columns") or [], "rows": data["rows"]}
    if isinstance(data, list) and data and all(isinstance(d, dict) for d in data):
        cols = list(dict.fromkeys(k for d in data for k in d))
        return {"columns": cols, "rows": [[d.get(c, "") for c in cols] for d in data]}
    return None


def _steps(comp):
    d = comp.get("data")
    if isinstance(d, list) and d and all(isinstance(x, dict) for x in d):
        return [{"title": str(x.get("title") or x.get("label") or x.get("name") or ""), "text": str(x.get("text") or x.get("description") or "")} for x in d]
    if comp.get("entities"):
        order = list(comp["entities"])
        rel = comp.get("relationships") or []
        if rel:  # follow sequence edges from the start node
            nxt = {r["from"]: r["to"] for r in rel}
            starts = [e for e in order if e not in set(nxt.values())]
            if starts:
                seq, cur = [], starts[0]
                while cur and cur not in seq:
                    seq.append(cur)
                    cur = nxt.get(cur)
                if len(seq) == len(order):
                    order = seq
        return [{"title": e, "text": ""} for e in order]
    return []


def _columns(comp):
    d = comp.get("data")
    if isinstance(d, dict) and isinstance(d.get("columns"), list):
        cols = d["columns"]
    elif isinstance(d, list):
        cols = d
    else:
        return None
    out = []
    for c in cols:
        if isinstance(c, dict):
            out.append({"title": str(c.get("title", "")), "points": [str(p) for p in c.get("points") or c.get("items") or []],
                        **({"highlight": True} if c.get("highlight") else {})})
    return out or None


def _outline(comp):
    """A tree or graph as an indented outline (fallback): children under their parents by relationships."""
    ents = list(comp.get("entities") or [])
    rel = comp.get("relationships") or []
    kids = {}
    for r in rel:
        kids.setdefault(r["from"], []).append(r["to"])
    child = {r["to"] for r in rel}
    roots = [e for e in ents if e not in child] or ents[:1]
    out = []
    for r in roots:
        if kids.get(r):
            out.append({"text": r, "sub": kids[r]})
        else:
            out.append(r)
    return out


def _sources(doc, s):
    ev = _index(doc)[0]
    ids = list(s.get("source_ids") or [])
    for comp in s.get("components") or []:
        ids += [e for e in comp.get("evidence_ids") or [] if comp.get("type") in QUANT]
    seen, out = set(), []
    for i in ids:
        e = ev.get(i)
        if not e:
            continue
        label = e.get("source", "").strip()
        if e.get("locator") and e["locator"].strip() and e["locator"].strip() not in label:
            label = f"{label}, {e['locator'].strip()}"
        if label and label not in seen:
            seen.add(label)
            out.append(label)
    return out


def adapt(doc):
    """Canonical slides → build.py slides. Returns (spec, deviations, mapping)."""
    slides, dev, mapping = [], [], []
    sec_no = 0
    for s in doc.get("slides") or []:
        if not isinstance(s, dict):
            continue
        role, comps = s.get("role"), [c for c in s.get("components") or [] if isinstance(c, dict)]
        used = set()
        out = {"title": s.get("headline", "")}
        if s.get("subtitle"):
            out["lead"] = s["subtitle"]
        texts = [c for c in comps if c.get("type") == "text"]
        callouts = [c for c in comps if c.get("type") == "callout"]
        exhibits = [c for c in comps if c.get("type") in ("metric", "chart", "table", "diagram", "image", "ui")]
        # The slide's exhibit: the one marked primary, else the first. Metrics travel together as one stats row.
        prim = next((c for c in exhibits if c.get("emphasis") == "primary"), exhibits[0] if exhibits else None)
        ptype = prim.get("type") if prim else None
        by = {t: ([prim] if ptype == t else []) for t in ("chart", "table", "diagram", "image", "ui")}
        by["metric"] = [c for c in exhibits if c.get("type") == "metric"] if ptype == "metric" else []
        notes = [n for n in (s.get("notes"), ("Transition: " + s["transition"]) if s.get("transition") else None) if n]

        def take(*cs):
            for c in cs:
                used.add(c.get("id"))

        if role == "cover":
            out = {"layout": "cover", "title": s.get("headline", ""), "subtitle": s.get("subtitle") or (_text_of(texts[0]) if texts else "")}
            take(*texts[:1])
        elif role == "section":
            sec_no += 1
            out = {"layout": "section", "title": s.get("headline", ""), "lead": s.get("subtitle") or (_text_of(texts[0]) if texts else ""), "number": sec_no}
            take(*texts[:1])
        elif by["table"]:
            t = by["table"][0]
            tb = _table(t.get("data"))
            if tb:
                out.update(layout="table", table=tb)
                take(t)
        elif by["chart"]:
            c = by["chart"][0]
            rows = _rows(c.get("data"))
            kind = c.get("exhibit_type") or "bar"
            if rows and BAR_EXHIBITS.search(kind):
                out.update(layout="chart", chart={"data": rows, "unit": (" " + c["units"]) if c.get("units") and not c["units"].startswith("%") else (c.get("units") or "")})
                take(c)
            else:
                tb = _table(c.get("data")) or ({"columns": ["", c.get("units") or "Value"], "rows": [[r["label"], r["value"]] for r in rows]} if rows else None)
                if tb:
                    out.update(layout="table", table=tb)
                    take(c)
                    dev.append({"slide": s.get("id"), "component": c.get("id"),
                                "deviation": f"{kind} chart shown as a table: this renderer draws bar charts only. Values unchanged."})
        elif by["metric"]:
            stats = []
            for m in by["metric"][:4]:
                d = m.get("data") if isinstance(m.get("data"), dict) else {}
                value = d.get("value", m.get("content"))
                if value is None:
                    continue
                unit = m.get("units") or ""
                v = str(value) + ((" " + unit) if unit and unit not in str(value) else "")
                stats.append({"value": v, "label": str(d.get("label") or d.get("context") or "")})
                take(m)
            if stats:
                out.update(layout="stats", stats=stats)
        elif by["diagram"]:
            dg = by["diagram"][0]
            kind = (dg.get("exhibit_type") or "") + " " + " ".join(r.get("type", "") for r in dg.get("relationships") or [])
            if PROCESS_EXHIBITS.search(kind) or (dg.get("relationships") and all(re.search(r"sequence|precedes|next|then|step", r.get("type", ""), re.I) for r in dg["relationships"])):
                steps = _steps(dg)
                if 2 <= len(steps) <= 6:
                    out.update(layout="process", steps=steps)
                    take(dg)
            elif COMPARE_EXHIBITS.search(kind) and _columns(dg):
                out.update(layout="comparison", columns=_columns(dg)[:3])
                take(dg)
            if dg.get("id") not in used:
                out.update(layout="bullets", bullets=_outline(dg) or [_text_of(dg)])
                take(dg)
                dev.append({"slide": s.get("id"), "component": dg.get("id"),
                            "deviation": f"{dg.get('exhibit_type') or 'diagram'} shown as an indented outline: this renderer has no tree, graph or causal diagram yet. Check the outline still reads as the intended relationship, or simplify the exhibit."})
        elif by["image"] or by["ui"]:
            im = (by["image"] or by["ui"])[0]
            if im.get("asset_ref"):
                out.update(layout="text_image", image=im["asset_ref"])
                take(im)
        # text: support for the primary exhibit, or the content itself
        rest = [t for t in texts if t.get("id") not in used]
        lay = out.get("layout")
        if lay == "chart":
            if callouts:
                out["takeaway"] = _text_of(callouts[0])
                take(callouts[0])
            if rest:
                out["body"] = "\n".join(_text_of(t) for t in rest)
                take(*rest)
        elif lay in ("stats", "text_image"):
            if rest:
                out["body"] = _lines("\n".join(_text_of(t) for t in rest))
                take(*rest)
        elif lay in ("table", "process", "comparison") and rest and len(" ".join(_text_of(t) for t in rest)) <= 160 and not out.get("lead"):
            out["lead"] = " ".join(_text_of(t) for t in rest)
            take(*rest)
        elif lay is None:
            if role in ("close", "decision") and len(rest) <= 2 and not callouts:
                out = {"layout": "closing", "title": s.get("headline", ""), "subtitle": _text_of(rest[0]) if rest else s.get("subtitle", "")}
                if len(rest) > 1:
                    out["cta"] = _text_of(rest[1])
                take(*rest)
            elif len(rest) >= 2 and all(len(_text_of(t)) <= 140 for t in rest) and len(rest) <= 6 and all("\n" in _text_of(t) or ":" in _text_of(t) for t in rest):
                items = []
                for t in rest:
                    head, _, body = _text_of(t).replace(": ", "\n", 1).partition("\n")
                    items.append({"title": head.strip(), "text": body.strip()})
                out.update(layout="cards", items=items)
                take(*rest)
            elif (len(rest) == 1 and len(_text_of(rest[0])) <= 220 and role in ("opening", "key_line", "close", "decision")
                  and not callouts and not _is_list(_text_of(rest[0]))):
                # One short line under the answer: a statement. A list (the key line) stays a list under the
                # headline at title size, not one big sentence with dashes for support.
                out = {"layout": "statement", "statement": s.get("headline", ""), "support": _text_of(rest[0])}
                take(rest[0])
            elif rest:
                out.update(layout="bullets", bullets=_lines("\n".join(("- " + _text_of(t)) if len(rest) > 1 and "\n" not in _text_of(t) else _text_of(t) for t in rest)))
                take(*rest)
            elif not comps:
                out = {"layout": "statement", "statement": s.get("headline", "")}
        if callouts and callouts[0].get("id") not in used and out.get("layout") == "bullets":
            out["aside"] = _text_of(callouts[0])
            take(callouts[0])
        # anything left is a footnote if it's short text, else a deviation
        notes_extra = []
        for c in comps:
            if c.get("id") in used:
                continue
            txt = _text_of(c)
            if c.get("type") in ("text", "callout") and txt and len(txt) <= 200:
                out["footnote"] = (out.get("footnote", "") + " " + txt).strip()
                take(c)
                dev.append({"slide": s.get("id"), "component": c.get("id"), "deviation": "shown as a footnote: the layout has room for one exhibit and its support."})
            else:
                dev.append({"slide": s.get("id"), "component": c.get("id"),
                            "deviation": f"{c.get('type')} not shown: one exhibit per slide in this renderer. Split the slide or move it to an appendix."})
                notes_extra.append(f"[Not shown on the slide: {c.get('type')} {c.get('id')}] {txt}".strip())
        lim = [l for c in comps if c.get("id") in used for l in (c.get("limitations") or [])]
        if lim:
            out["footnote"] = (out.get("footnote", "") + " " + " ".join(lim)).strip()
        src = _sources(doc, s)
        if src and out.get("layout") not in ("cover", "section", "closing"):
            out["source"] = src
        if notes or notes_extra:
            out["notes"] = "\n\n".join(notes + notes_extra)
        out.setdefault("layout", "statement" if not out.get("bullets") else "bullets")
        if out["layout"] == "statement" and "statement" not in out:
            out["statement"] = s.get("headline", "")
        slides.append(out)
        mapping.append({"slide": s.get("id"), "role": role, "layout": out["layout"]})
    return {"slides": slides}, dev, mapping


def gate_report(doc, check_result, report, deviations, rendered=True):
    """The skill's validation object after a build: G11 from fitting, deviations listed, render status."""
    gates = []
    for g in check_result["gates"]:
        if g["id"].startswith("G11"):
            f = report.get("warnings") or []
            notes = report.get("notes") or []
            g = _gate("G11", "fail" if f else ("not_verified" if not rendered else "pass"),
                      f + notes, repair="Cut the copy to the budget, split the slide, or change the exhibit." if f else None)
            if not f and rendered:
                g["findings"].append("Fitted with the fonts' real metrics; verified against Slides' layout in past readbacks, not for this deck.")
        if g["id"].startswith("G10") and any("outline" in d["deviation"] or "table" in d["deviation"] for d in deviations):
            g = _gate("G10", "not_verified", [f"{d['component']}: {d['deviation']}" for d in deviations], [d["component"] for d in deviations])
        gates.append(g)
    unresolved = [f for g in gates if g["status"] == "fail" for f in g["findings"]]
    status = check_result["status"]
    if status == "ready" and (unresolved or deviations):
        status = "provisional"
    return {"status": status, "gates": gates, "unresolved": unresolved[:40],
            "deviations": [f"{d['slide']}/{d['component']}: {d['deviation']}" for d in deviations],
            "render_status": "rendered_unverified" if rendered else "spec_only"}
