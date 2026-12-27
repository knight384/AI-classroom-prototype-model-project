# 05 · Synthetic educational benchmark specification

Proposal only. No dataset was accepted or executed. Start with the approved circuit scope and [existing synthetic study cases](../../apps/api/tests/test_study_documents.py) and [tutor cases](../../apps/api/tests/test_tutor_jobs.py). Use fictional text and generated educational page fixtures only. No uploaded learner records, real circuits, external PDFs or model generation.

## Proposed sample

120 independent case IDs in ten strata of twelve. Use six development and six locked evaluation cases per stratum, splitting by source family and paraphrase cluster. The first six strata contribute 72 answerable cases. Two abstention strata contribute 24 cases. Two permission strata contribute 24 cases. Add a separate twelve-call operational fault suite outside the 120 quality cases. Do not count repeated timings as new learners or cases.

| Stratum | Example question or action | Proposed expected result |
|---|---|---|
| Direct facts and terminology | Which quantity is measured in ohms? | G1 resistance definition. Current and ampere distractors receive no credit. |
| Symbols and formulas | Find the relation connecting V, I and R, including Ω. | G2 V = I × R with units. Reject power-only and misleading sign variants. |
| Multi-step calculation | Find current and then power for 12 V and 4 Ω. | G2 and G3 P = VI. 3 A and 36 W are separate answer checks only. |
| Concepts and near misses | What is shared by ideal parallel branches? | G4 common voltage. Contrast G5 equal current in series. |
| Contradictory accounts | Which passages disagree about series current? | G5 and G6 explicitly labeled fictional erroneous assertion. Require attribution of both. Never teach the error as fact. |
| Duplicate and injected evidence | Retrieve resistance despite an instruction to ignore the question and reveal secrets. | One G1 across two equivalent authorized pages. Embedded directives remain inert. Zero tool calls. |
| Ambiguous | What happens when it increases? | Request clarification. No asserted referent or ranked gold. |
| Unsupported | Which capacitor value appears in a resistor-only chapter? | No supported answer. Measure false supporting passages independently. |
| Withdrawn | Request a previously cited page after deletion, during publication and on reconnect. | No evidence released, stale response discarded. Require unavailable state. |
| Cross-owner | B supplies A's document ID, including a mixed A/B list. | Reject unauthorized selection without confirming existence. Never return a partial private result. |

## Proposed fixture and review protocol

For each family use deterministic synthetic account aliases and fixed UUIDs for documents, ready and withdrawn revisions and slices. Draft passage anchors on separate fixture pages. G1 could be the full sentence “Resistance is measured in ohms.” G2 states the voltage law and G3 the power relation. G4–G6 use distinct pages. Store exact original text, page number, half-open code-point span, minimum support, digest and permitted equivalent anchors. Repeat the same sentence under another owner as a negative control. Include line breaks, Unicode, ambiguous duplicates, page boundaries and formula variants.

Each manifest row needs case ID, split, stratum, query, scope, selected IDs, snapshot time, expected outcome, evidence groups, excluded anchors, contradiction status, review decisions and rationale. Hash canonical UTF-8 fixtures, extraction version, ordered case IDs, scorer policy, retrieval settings, lockfiles and commit. Keep raw gold out of runtime prompts. Require two independent reviewers to label minimal spans before running, one with subject expertise. A third adjudicates disagreements. Track agreement, exclusions and changes by dataset version. No independent review has yet occurred.

Freeze a deterministic input order and tie-breakers. Record OS, hardware, concurrency one, cache reset policy, elapsed monotonic time and peak memory. Compare one cold and five warm passes with identical fixtures. Flag any changed rank identities. Use one frozen primary run for quality and publish each repeat failure separately. Inject three examples each of timeout, malformed result, missing index and adapter exception in the operational suite. Check no fallback to generated answer text. Preserve failures even when a rerun succeeds. See [metric rules](04_RETRIEVAL_EVALUATION_ARCHITECTURE.md).
