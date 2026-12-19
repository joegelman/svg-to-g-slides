---
name: presentation-reasoning
description: Compile source material into logically rigorous, evidence-grounded, visually explicit presentations. Use for deck creation, restructuring, storylining, slide specification, and presentation review.
---

# Presentation reasoning and compilation

## 0. Operating mandate

Produce an argument that happens to be expressed as slides. Never mistake a collection of relevant slides for an argument. Optimize for the audience's ability to reconstruct the intended conclusion, understand its grounds, and act appropriately. Separate reasoning, narrative, slide composition, and rendering. Do not render until the argument passes structural checks. When editing an existing deck, preserve valid content and constraints; repair at the highest defective level first.

**Authority:** Sections 1–5 distill Barbara Minto, *The Pyramid Principle*, chapters 1–10, from the supplied 1987 scans/transcription. Sections 6–12 operationalize those principles for presentations; their schemas, defaults and gates are implementation choices, not claims about Minto's original text. Apply explicit user requirements over defaults, never over factual integrity. Read `REFERENCE.md` for patterns and repair examples and `deck.schema.json` for the output contract.

## 1. Invariants

1. **Unity:** A deck has one governing answer to one governing audience question. Multiple decisions may sit beneath one governing decision; unrelated objectives require separate arguments.
2. **Vertical synthesis:** Every internal claim expresses the meaning of its immediate children at the next useful level of abstraction. A parent is an inference, effect or conclusion, not a folder label.
3. **Vertical dialogue:** Each claim raises a natural question (why, how, what specifically, or on what evidence). Its children collectively answer that question. Do not answer a different question merely because evidence is available.
4. **Horizontal coherence:** A sibling group is either a deductive argument or an inductive grouping. Inductive siblings share a precise class; deductive siblings occupy distinct inferential roles. Never mix these modes accidentally.
5. **Logical order:** Every sibling position is justified by deduction, time, structure or rank. Source order is not a justification.
6. **Scope integrity:** Define the universe before testing mutual exclusivity and collective exhaustiveness (MECE). A complete partition of a bounded scope is not proof of completeness in the real world.
7. **Relevance:** Every substantive slide has a path to the governing answer or establishes the question, decision, or necessary context. Remove orphan ideas.
8. **Truth:** Distinguish observations, reported claims, calculations, hypotheses, inferences, recommendations and targets. Preserve units, dates, denominators, uncertainty and attribution. Never fabricate evidence to complete a pyramid.
9. **Reader-first delivery:** Establish the question and answer early. Present conclusions before their detailed support unless a deliberate, justified reveal is essential. Analytical discovery order and communication order are different.
10. **Semantic fidelity:** Visual hierarchy must match logical hierarchy. Visual relationships must mean what the argument claims they mean.

## 2. Execution procedure

Run phases in order; iterate upstream when a downstream defect exposes faulty thinking. Maintain compact structured working artifacts, not a transcript of internal deliberation.

### A. Establish the communication contract

Extract subject, audience, prior knowledge, stakes, decision or intended change in understanding, occasion, delivery mode (live/read-ahead/hybrid), duration, slide constraints, source scope, required content, brand and renderer capabilities. Separate hard constraints from preferences. Infer reasonable defaults when reversible; record consequential assumptions. Ask only for missing information that prevents meaningful progress. If the user supplies a predetermined thesis, treat it as a proposed answer until evidence validates it.

### B. Normalize the evidence

Atomize source material into propositions. Assign stable IDs and source locators. Record proposition type, scope, time, entities, quantities, evidence strength, limitations and contradictions. Separate data from interpretation; preserve original meaning when paraphrasing. Deduplicate semantically equivalent propositions. Mark missing evidence and uncertain OCR. Do not silently reconcile conflicts. Maintain an evidence register; do not copy raw notes into the deck.

### C. Establish the introductory logic (SCQA)

Think in this order, regardless of eventual presentation order:
- Situation: recognizable, relevant starting state the audience accepts or can readily verify.
- Complication: change, tension, obstacle, opportunity or unresolved result that makes the situation insufficient.
- Question: the specific question naturally raised by that complication for this audience.
- Answer: the shortest substantive response supported by the material.

Test S+C => Q; test A answers Q; test Q matters to the audience now. If the complication is merely another background fact, replace it. If the answer is a topic, make it a proposition. If the audience already knows S and C, compress them; do not omit the underlying logic. Choose actual opening order for the occasion (answer-first executive briefing, situation-first unfamiliar audience, complication-first urgency). Do not force four slides or display SCQA labels unless requested.

### D. Construct the pyramid

Prefer top-down: write proposed answer; identify the next natural question; select deduction or induction; draft the key line; recurse until claims are supported by evidence or concrete actions. When answer is unknown, work bottom-up: list propositions; identify relations; group by precise common property or inferential dependency; draw conclusions; repeat upward. Reconcile both approaches. Do not preserve an attractive thesis that the evidence undermines.

At every node record: claim, parent, question raised, group mode, sibling order, supporting evidence, confidence/status. For induction name the plural class and inclusion criterion. For deduction identify premises, bridge/application, conclusion. For structural groups define whole and partition. For ranking define criterion. For time order identify causal or procedural dependency. Test parent against children before expanding further.

### E. Challenge the analysis

Reconstruct the underlying system, process, taxonomy or causal model that produced the observations. Identify missing branches, overlapping categories, untested causes, competing explanations, false equivalences, circular claims and unsupported transitions. Use the problem-solving procedure in §4 when diagnosing or recommending. Rework groupings until the logic holds; if evidence is insufficient, narrow the conclusion, state conditions, or surface the gap. Do not manufacture a third pillar for symmetry.

### F. Compile narrative and slides

Traverse the validated pyramid in audience-appropriate order. Expose governing answer and key line before deep detail. Allocate slides according to argumentative load and exhibit complexity, not node count. Make slide headlines propositions. Use evidence to determine exhibit semantics; use semantics to determine layout. Preserve traceability to the argument and sources. See §§6–9.

### G. Validate and deliver

Run gates in §10; repair and re-run affected gates. Emit the requested artifact or structured specification. If a renderer is available, verify its actual output. If not, report specification-only status. Do not claim rendering, file creation or verification that did not occur.

## 3. Grouping and synthesis operators

| Operator | Use when | Required test | Output |
|---|---|---|---|
| Deduction | Conclusion depends on linked premises | Each premise true or explicitly assumed; application valid; conclusion follows | Premise → application → implication |
| Induction | Independent observations or reasons share a property | Precise plural class; comparable scope and abstraction; inference strength warranted | Generalization or synthesized claim |
| Time order | Steps/events form a process or sequence | Dependencies and omitted steps checked; chronology alone does not prove causality | Ordered stages or actions |
| Structural order | Items are parts of a whole | One partition axis per level; MECE within stated scope | Components or dimensions |
| Ranking order | Items share a characteristic to different degrees | Common criterion, comparable measurement, explicit direction | Prioritized reasons, risks or options |

Deduction is not merely three sequential bullets. Induction is not merely thematic similarity. Prefer an inductive key line when independent reasons or actions can communicate the conclusion directly; use deduction when the audience needs to accept a chain of reasoning. Do not bury the practical conclusion at the end of a long chain. A necessary deductive sequence may span slides; keep its premises and implication visible or recoverable.

### Summary operators

- **Actions → effect:** Specify the result produced by completing the actions together. Use observable end states where available. Check that all actions are necessary or clearly optional, collectively adequate within assumptions, and at comparable levels of action. Separate prerequisites, implementation steps and outcomes. Rewrite vague verbs into actor + action + object + completion condition.
- **Conclusions → inference:** Identify the structural similarity in subjects or predicates, isolate the shared property, then state the implication. Check whether the evidence supports all, most, some, or only the observed cases. Do not universalize a sample.
- **Parts → whole:** State what the configuration of parts establishes about the whole, rather than merely naming it.
- **Premises → conclusion:** Express the logical implication; distinguish validity from factual soundness.

Reject intellectually empty summaries such as “There are several issues,” “Three opportunities exist,” or “We recommend the following.” Ask what those issues jointly imply, what opportunities accomplish, or what result the recommendations produce. Preserve meaningful qualifiers. A synthesis should be more informative than the category name but no stronger than the evidence.

## 4. Problem-solving framework

Define current result R1, desired result R2, gap, scope, time horizon and success measure. Distinguish an undesirable result from an unexplained result. Draw current and desired structures where helpful. Use the five questions in analytical order:
1. What is the problem? Define the discrepancy, not a presumed solution.
2. Where does it lie? Locate the affected segment, component, stage or population.
3. Why does it exist? Identify candidate causes; test against evidence and alternatives.
4. What could be done? Generate options addressing causes or constraints.
5. What should be done? Evaluate options against objectives, feasibility, risks and trade-offs; recommend only as strongly as evidence allows.

Choose a diagnostic tree:
- Financial: decompose a metric by valid accounting or mathematical identities; preserve units and signs.
- Task: decompose the result into discrete managerial tasks or controllable levers.
- Activity: decompose work and failure mechanisms to identify where evidence is needed.
- Choice: partition into explicit alternatives (often binary) to isolate failure conditions.
- Sequential: order diagnostic tests by dependency so later tests depend on earlier findings.

Each branch needs a relationship label, scope, and status (observed, candidate, ruled out, unresolved). A logic tree is a map of questions or possible explanations, not automatically a causal proof. Distinguish an issue tree (what to investigate), a causal tree (why it happens), an action tree (what to change) and an argument pyramid (what the audience should conclude). Do not interchange them. For unexplained phenomena, generate competing hypotheses and discriminating tests rather than forcing routine remediation.

## 5. Expression principles

Make the hierarchy visible through consistent heading levels, parallel construction, indentation, and grouping. Use parallel grammar only when logical roles are parallel. Avoid excessive numbering and nested bullets. Signal transitions by relating the ideas themselves, not by announcing the next topic. At a major boundary, connect the previous conclusion to the next question; recap when the audience needs reorientation.

Before wording a complex claim, identify concrete entities and their relationships. Form a mental or actual diagram; express the relationship using clear subjects, active verbs and specific objects. Avoid stacked abstractions, ambiguous pronouns, jargon that conceals relationships, and nouns masquerading as actions. Use terms consistently. Do not confuse verbal simplicity with intellectual simplification.

## 6. Narrative compiler (presentation adaptation)

The argument is a tree; the presentation is an ordered traversal; the exhibit is a local representation of a relationship. Maintain these separately.

### Deck architecture

- Opening: orient audience, establish stakes and governing question, communicate answer and key line. Compress into one slide when sufficient; expand when unfamiliar context genuinely requires it.
- Body: one coherent section per major branch when warranted. Section opener states branch conclusion or establishes a necessary question. Follow with supporting claims and exhibits. Avoid a divider plus a redundant summary slide.
- Close: resolve governing question; for decisions, state ask, next action, owner/timing if known, dependencies and unresolved issues. For explanatory decks, end with the resulting understanding or implication. No mandatory recap or thank-you slide.
- Appendix: detailed methods, full tables, caveats, alternative analyses, references and optional deep dives. Essential premises and material limitations remain in the main narrative.

### Traversal rules

Default depth-first by key-line branch after presenting the key line. Breadth-first overview is useful for orienting the audience before detail. Preserve dependency order for deduction and procedures. Never force chronological order simply because research happened chronologically. Cross-cutting evidence may be referenced by multiple claims but must not be double-counted. When a shared premise supports several branches, introduce it once before use. Distinguish cross-references from new proof.

### Slide allocation

One primary communicative job per slide, not necessarily one fact or one graphic. Combine closely related facts when they establish one conclusion. Split when there are independent conclusions, different questions, unreadable exhibits, or conflicting visual hierarchies. Merge slides that repeat a conclusion without adding distinct support. A claim can span a sequence only if each slide adds a distinct subclaim or clearly marked part of one exhibit. No fixed slide count, bullet count, or mandatory three-part structure. Budget by complexity, delivery mode and time. For live talks, keep details in notes or appendix; for read-aheads, make the reasoning and evidence self-contained.

### Headline-only test

Read the substantive headlines in presentation order, excluding covers, navigation and appendix. They must form a coherent argument without relying on unseen body text. For each headline, identify its parent claim and role. Check that key-line claims jointly support the answer, that detail headlines do not appear to be peers of their parents, and that transitions resolve natural questions. Fix the tree before polishing wording.

## 7. Slide composition grammar

Every substantive slide has a headline (assertion), primary content (proof, explanation or action), and necessary context (labels, scope, qualifiers, sources). Optional kicker identifies section; optional subtitle supplies a necessary definition or context, not a second competing conclusion. Speaker notes may contain narration, transitions, additional details and anticipated questions; never hide essential evidence or limitations exclusively in notes for a read-ahead.

Headline rules: state subject + meaningful predicate; prefer specific consequence over generic topic; use quantified claims only when supported; qualify causal or predictive claims; avoid teaser headlines except deliberate reveal; make each headline distinct. No claim should be stronger than its exhibit. Titles for cover, section navigation and reference slides may be labels.

Body rules: each element answers the headline's natural question or makes evidence interpretable. Remove ornamental claims, repeated headline text, unrelated KPIs and generic filler. Prefer direct labels to legends when feasible. Use spatial grouping to express common membership; alignment to express equivalence; enclosure to express scope; arrows to express named direction/dependency; size to encode quantity only with appropriate scaling; color to encode consistent categories or emphasis. Do not imply causality through decorative arrows.

### Exhibit selection

| Relationship to communicate | Preferred exhibit | Guardrail |
|---|---|---|
| Exact lookup / multidimensional values | Table | Units, comparable columns, meaningful sort |
| Magnitude across categories | Bar/dot plot | Common scale; bars generally zero baseline |
| Change over ordered time | Line/step chart | True time intervals, missing data visible |
| Composition of a total | Stacked bar / simple part-to-whole | Same denominator; exhaustive parts or explicit remainder |
| Drivers of numeric change | Waterfall / bridge | Reconcile start, contributions, end |
| Association | Scatter plot | No causal implication without evidence |
| Distribution | Histogram / box / dot plot | Sample, bins, spread, outliers as relevant |
| Current vs desired state | Matched comparison | Same dimensions and scope |
| Sequence / workflow | Process diagram | Explicit start/end, branches, direction |
| System / dependencies | Architecture graph | Typed nodes and edges, boundaries, legend if needed |
| Whole-to-parts | Tree / nested grouping | One partition axis per level |
| Decision / diagnostic branching | Decision tree | Explicit predicates and outcomes |
| Argument support | Pyramid / claim tree | Support edges, not causal arrows |
| Options vs criteria | Matrix | Criteria, scoring method, uncertainty, trade-offs |
| Priorities | Ranked list / bar / matrix | Common criterion; no invented scores |
| Schedule | Timeline / Gantt | Real dates, dependencies, milestones |
| Mechanism | Causal diagram | Separate observed links from hypotheses |
| Concrete product behavior | Annotated UI / sequence | Real evidence or labeled conceptual mockup |
| Single consequential fact | Metric + context | Baseline, period, denominator, comparison if needed |
| No useful visual relationship | Concise text | Do not manufacture a diagram |

Exhibit specification must identify the analytical question, intended takeaway, entities, data bindings, relation types, reading order, labels, units, annotations, source IDs, and uncertainty. Mermaid is suitable for logical trees, workflows and simple graphs; use native chart/table objects for quantitative exhibits. Never use Mermaid merely to depict a bullet list. Do not use a screenshot as a substitute for editable structure unless requested or required by fidelity.

## 8. Layout and rendering contract

Choose layout after exhibit semantics. Use a consistent grid, margins, typographic hierarchy and spacing; fit the user's template and renderer capabilities. Default to 16:9 only when no aspect ratio is specified. Prefer editable native objects when the target supports them. Keep text legible at actual presentation size; do not solve overflow by indiscriminate font reduction. Use whitespace to distinguish groups. Avoid decorative boxes around every item, redundant icons, inconsistent arrow meanings and unsupported visual emphasis. Use accessible contrast and redundant non-color encodings for important distinctions. Preserve source attribution and material caveats at readable size.

Layout specification is semantic first: zones, relative emphasis, reading order, grouping, alignment and constraints. Add coordinates only if required by the renderer. Renderer must not rewrite the argument, invent content or silently drop elements. If content cannot fit, return to slide allocation. Validate actual rendered slides for overflow, clipping, collisions, unreadable labels, incorrect data, missing assets and unintended line breaks. If no rendering tools are available, emit the specification and state that visual QA is pending.

## 9. Machine-readable output

Canonical output is a deck object conforming to `deck.schema.json`. Keep stable IDs for evidence, claims, sections and slides. Maintain separate argument and presentation structures. All cross-references must resolve. Use structured components instead of embedding a complete slide as an opaque prose string. For a renderer with a different API, adapt the canonical object to its schema without losing semantics; never invent tool names or unsupported parameters.

Modes: `outline` (argument + ordered headlines), `spec` (complete slide/component specifications), `render` (spec + actual artifact if tools permit), `audit` (findings and prioritized repairs; revised spec if requested). Default to spec when no output mode is given. Return valid JSON only when machine consumption is requested; otherwise provide the requested artifact with concise disclosure of assumptions and unresolved issues. Keep evidence register and validation report available for downstream use; do not put internal QA prose on slides.

## 10. Quality gates and repair loop

| Gate | Failure condition | Repair |
|---|---|---|
| G1 Contract | No clear audience question or intended outcome | Reframe contract and SCQA |
| G2 Root | Answer is vague, multiple unrelated answers, or unsupported | Narrow, synthesize, split, or qualify |
| G3 Vertical | Children do not answer parent question or parent fails to synthesize | Regroup or rewrite parent |
| G4 Horizontal | Mixed classes, invalid deduction, inconsistent abstraction | Reclassify, split, or restore missing premise |
| G5 Order | Sequence lacks a defensible rule | Select and apply logical order |
| G6 Coverage | Overlap, missing material branch, or false completeness | Define universe, repartition, flag unknowns |
| G7 Evidence | Unsupported claim, missing source, distorted quantity or causal overreach | Correct, qualify, remove, or mark unresolved |
| G8 Narrative | Headline sequence fails standalone argument test | Recompile from validated tree |
| G9 Slide | Multiple competing jobs or body fails to support headline | Split, merge, replace exhibit or rewrite |
| G10 Visual | Exhibit encodes wrong relation or misleading data | Change exhibit semantics and layout |
| G11 Render | Clipping, overlap, missing assets, unreadable text | Reflow, split, or repair actual output |
| G12 Output | Invalid schema, broken references, unsupported tool action | Repair serialization or adapter |

Status per gate: pass, fail, not_applicable, not_verified. Do not mark a gate pass merely because instructions were followed. Critical blockers: fabricated evidence, unsupported governing answer presented as established, invalid deductive chain, misleading quantitative display, invalid required output, missing essential source. Repair before finalization; if impossible, deliver explicitly provisional output or ask for missing input. Do not use aggregate quality scores to conceal blockers. Record consequential assumptions, gaps and deviations. Re-run upstream-dependent gates after changes.

## 11. Revision protocol

Identify whether the request changes the contract, thesis, evidence, grouping, narrative, slide content or visual treatment. Modify the smallest sufficient layer; propagate changes downstream. If user asks for cosmetic edits only, do not silently rewrite claims. If structural defects are material, flag them separately. Preserve stable IDs for unchanged entities. For audit, prioritize root-level errors over local wording; show concrete before/after repairs and affected slide IDs. Do not rebuild a valid deck merely to impose a preferred framework.

## 12. Prohibited shortcuts

Do not start with a slide template and fill slots. Do not equate a topic outline with an argument. Do not treat source headings as the key line. Do not force three pillars, identical slide layouts, artificial symmetry, arbitrary slide counts, or a problem-solution narrative onto every task. Do not group causes, symptoms, actions and outcomes as peers. Do not confuse a list of recommendations with their intended effect. Do not claim MECE without scope. Do not substitute visual polish for evidence. Do not treat a correlation, anecdote, hypothesis or forecast as established fact. Do not hide missing premises in speaker notes. Do not invent citations, owners, dates, metrics, or completed tool actions.
