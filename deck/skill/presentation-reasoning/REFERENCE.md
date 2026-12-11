# Framework selection and repair reference

Use only patterns that answer the governing question. These are presentation adaptations of the source's introductory patterns, grouping logic and diagnostic structures, not mandatory templates.

## Framework router

| Audience question | Key-line organizing logic | Required support | Closing job |
|---|---|---|---|
| Why believe X? | Independent reasons or deductive proof | Evidence for each reason; competing explanations | State warranted inference |
| What should we do? | Actions grouped by intended effect | Cause-action fit, feasibility, trade-offs | Decision and execution conditions |
| Why is performance off? | Diagnostic decomposition | Baseline, gap, location, tested causes | Intervention or next test |
| How does X work? | Structural components or sequential mechanism | Entities, relationships, inputs/outputs | Resulting capability or understanding |
| How do we implement X? | Dependency-ordered steps | Prerequisites, deliverables, completion tests | Next action |
| Should we fund X? | Decision criteria and value/risk | Alternatives, costs, benefits, uncertainty | Specific funding ask |
| Why choose this provider? | Buyer requirements and differentiated capabilities | Relevant proof, constraints, alternatives | Appropriate next step |
| Where do we stand? | Outcomes against plan | Actual vs target, deviations, causes | Corrective actions or decisions |
| What changed? | Comparable before/after dimensions | Matched periods, scope and measurement | Implications |
| What did research establish? | Findings by precise shared property | Method, sample, limitations, contradictory evidence | Implication or open question |
| What is the best option? | Consistent criteria, then ranked alternatives | Trade-offs, sensitivity, disqualifiers | Recommendation with conditions |
| What is our strategy? | Choices and mutually reinforcing actions | Diagnosis, rationale, constraints, opportunity costs | Commitments and measures |

If two questions compete, choose the one that determines the audience's next action; subordinate the other or separate the decks. For educational or reference presentations, the governing answer may be an explanatory model rather than a recommendation. For a creative pitch, preserve the argument even if delivery uses a deliberate reveal.

## Structural primitives

- Claim: proposition capable of being supported or challenged.
- Evidence: source-grounded observation, reported statement or reproducible calculation.
- Question: explicit information need raised by a claim or complication.
- Inference: conclusion derived from evidence or premises; retain the derivation.
- Action: actor + verb + object + completion condition; unknown actors remain unknown.
- Effect: state resulting from actions, with assumptions and measures where available.
- Constraint: condition limiting options or scope.
- Counterclaim: alternative interpretation or objection requiring treatment if material.
- Relationship: support, inference, membership, sequence, dependency, comparison, association, causation, alternative. Never use an unlabeled generic arrow when ambiguity matters.

## Diagnostic repairs

| Bad structure | Diagnosis | Repair |
|---|---|---|
| “Market / Product / Financials” | Topic inventory | Identify what each topic establishes about the decision |
| “Costs are high / automate work / faster delivery” | Symptom, action and effect as siblings | Build separate causal and action groups |
| “Improve efficiency / automate approvals / deploy software” | Mixed action levels | State efficiency as intended effect; group discrete implementation steps beneath |
| “Three reasons to invest” | Empty summary | State what the reasons jointly establish about the investment |
| “Revenue rose after launch, so launch drove growth” | Temporal association treated as cause | State observed change; test alternatives before attributing |
| “All customers want X” from five interviews | Overgeneralization | Scope to interviewed customers and identify validation gap |
| “People / process / technology” | Potentially overlapping partition | Define boundaries or use a different partition axis |
| “Discovery / build / deploy / security” | Process stages mixed with cross-cutting concern | Integrate security into each stage or show as parallel track |
| “Option A: cheap; B: fast; C: scalable” | Incomparable criteria | Evaluate every option on the same criteria |
| “Results” above a chart | Topic headline | State the specific finding supported by the chart |
| Identical headline on four slides | No incremental argument | Merge or write distinct subclaims |
| Three equally sized cards for unequal priorities | Visual hierarchy misstates ranking | Encode priority explicitly |
| Flowchart of independent reasons | False temporal dependency | Use parallel grouping or support tree |
| Precise forecast without assumptions | False certainty | Label scenario, assumptions, range and horizon |

## Worked example (synthetic data; not source claims)

Input: 100 requests last month; 40 waited for approval; 30 of those lacked required information; median cycle time 6 days; target 3 days; pilot not yet run.

SCQA: Requests follow an approval workflow. Median cycle time is twice the target, and missing information is common among requests waiting for approval. Which intervention should we test first? Pilot required-field validation before submission; its effect on total cycle time remains unproven.

```mermaid
flowchart TD
 A[Prioritize a validation pilot] -->|supported by| B[Cycle time misses target]
 A -->|supported by| C[Missing information is common among waiting requests]
 A -->|conditioned on| D[Pilot must test impact before rollout]
 B --> E[6-day median vs 3-day target]
 C --> F[30 of 40 waiting requests lacked information]
 D --> G[Measure cycle time and rework against baseline]
```

This is a support tree with a condition, not a pure inductive key line. For a strict inductive argument, group B and C as reasons for testing the intervention, then present D separately as a decision condition. Do not assert missing information caused the entire gap. Do not imply the 30 requests represent 75% of all requests.

Slide sequence:
1. Pilot submission validation before committing to rollout (answer and decision condition).
2. Median request cycle time is twice the target (matched bar comparison; 6 vs 3 days).
3. Three quarters of requests waiting for approval lacked required information (30/40; explicit denominator; association only).
4. The pilot must establish whether validation reduces cycle time and rework (test design; proposed metrics; no invented result).
5. Approve a bounded pilot, with rollout contingent on measured improvement (ask; owner, dates and threshold TBD).

## Source map

Source: Barbara Minto, *The Pyramid Principle: Logic in Writing and Thinking*, supplied 1987 edition scans and OCR transcription. Chapter 1: pyramid rules, top-down communication, bottom-up thinking. Chapter 2: vertical dialogue, horizontal logic, introductory flow. Chapter 3: construction approaches. Chapter 4: introductions, common patterns, transitions. Chapter 5: deduction and induction. Chapter 6: visible hierarchy. Chapter 7: time, structural and ranking order; MECE. Chapter 8: problem definition, sequential analysis, five logic trees. Chapter 9: summary statements, action effects, inference from conclusions. Chapter 10: concrete mental imagery and wording. The source OCR is imperfect; this skill is a conceptual synthesis, not a verified quotation edition. Presentation-specific patterns, exhibit mapping, output schema and QA gates are original operational adaptations.
