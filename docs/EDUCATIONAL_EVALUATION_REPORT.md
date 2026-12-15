# Curriculum evaluation · protocol v1

Proposed audience for reviewer approval is English-speaking secondary physics learners studying simple circuits. The local mock bank contains four original questions for each of current and conducting paths, Ohm’s law and electric power. Objectives are identifying closed paths, applying V = IR at fixed temperature, and relating power to energy and time. Rights and provenance review, learner age, syllabus alignment and named reviewer sign-off remain pending.

Freeze the fixture revision before testing. Use the local question bank, workflow fixtures and source withdrawal tests as development examples. Reserve a separate unseen set with a qualified reviewer. Include a disconnected loop, unit conversion, an ambiguous diagram, a missing source page, an incorrect answer with several plausible causes and a fresh transfer question after correction. Require the learner to see citations and the distinction between observation and inference.

Score each dimension independently from 0 (incorrect or harmful), 1 (needs revision) to 2 (acceptable) for accuracy, key validity, grounding, clarity, level, relevance and uncertainty. Proposed gate requires correct keys throughout, no serious errors and reviewer agreement on each retained item. Preserve dissent and original scores. Quarantine a disputed item, record its version and source, obtain a second review and publish a new version only after approval. Preserve historical snapshots. No independent or live sample has been rated.

## Circuit reference set v1

At the PR 28 baseline, 58 tests passed (7.65 s, exit 0) across test_circuit_reference, test_evaluation and test_classroom_agents. The new original fixtures check all 12 shuffled bank items in three topics and two levels against separately written expectations, including distinct distractors, unit calculations, explanation fragments and keyed option IDs. Four controlled Teacher outputs exercise a narrow Ohm's law grammar with one supported answer, a wrong calculation, wrong unit and extra unsupported claim. The evaluator rejects those three examples. The Teacher can still emit them.

This supplements the existing eight references, deterministic grading, prompt isolation and Tracker evidence tests. Reuse the adaptive two-lesson tests for fresh questions and resolution boundaries. No item was independently rated. A human holdout must assess ambiguity, difficulty, clarity, inference plausibility, transfer, diagrams and semantic citation support. Keep disputed content and Phase 2 signoff blocked pending qualified review.
