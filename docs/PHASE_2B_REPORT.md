# Phase 2B classroom agents

## Scope and development exception

The owner approved Phase 2B development while live Gemini verification and remaining review gates are deferred. This branch starts at the Phase 2A provider commit `5dac41b`. The prior gates remain open. The production LangGraph workflow, persistence, accounts and frontend integration remain future work.

The reference PDF informed the four roles, plaintext teaching style, 180-word explanation limit, 50-word doubt-answer limit, default three questions and two doubts, deterministic grading and one batch for incorrect answers. The design adds typed boundaries, reliable evidence linkage, safe failure and strict projections.

## Application interfaces

| Entry point | Input and output |
| --- | --- |
| `TeacherAgent.explain(context)` | Receives a topic and up to three previous observations. Returns a typed lesson capped at 180 words. Only observations tied to allowed concepts enter the prompt. |
| `TeacherAgent.answer_doubts(topic, explanation, doubts)` | Requests indexed answers with explicit false-premise correction and a 50-word limit per answer. Verifies exact index coverage and binds responses to stable doubt IDs. |
| `QuizMasterAgent.generate(context, explanation, count=3)` | Creates an internal quiz. Allowed concepts come from the supplied topic. A relevant prior observation, when available, selects the first question's retest concept. |
| `ClassmateAgent.generate(topic, explanation, count=2)` | Produces distinct doubts from current lesson data and receives no previous observations. |
| `TrackerAgent.grade(quiz, answers)` | Produces ordered, deterministic question results and a computed score. No model call. |
| `TrackerAgent.assess(quiz, answers)` | Grades first, then optionally requests one batch covering all wrong answers. Returns tentative observations linked to authoritative quiz and grading evidence. |
| `InternalQuiz.for_learner()` | Creates a separate learner DTO with IDs, concept IDs, stems and options. The answer-key field is absent. |

Agents depend on `LLMProvider` with its existing deadlines, cancellation, typed results, and error categories. Their return metadata identifies the prompt and its version, provider calls and quiz correction count. The agents share no mutable student state.

## Domain, prompts and safeguards

- Topic and concept identifiers are validated slugs. Duplicate concept IDs, blank topics, control characters and oversized text are rejected. Student context carries learning observations without a student identifier.
- Centralized prompts use version `1.0`: `teacher.explanation`, `teacher.doubts`, `quiz.generate`, `classmate.doubts`, and `tracker.misconceptions`. System instructions are separate from JSON-encoded untrusted educational data. Output validation and limited input fields enforce the application boundary.
- Quiz questions use stable UUID5 identifiers derived from topic and normalized stem. A future submission flow must scope question IDs to its immutable quiz. Four distinct options use fixed A through D identifiers and one private designated answer. Reject duplicate or near-duplicate stems, invalid option sets, unknown concepts, incorrect counts, and retest concept mismatches.
- A quiz can make one full replacement request for malformed provider output or structural failure. Permanent provider errors and cancellations propagate. A supplied `QuizQualityGate` can reject a quiz after structural validation. No automatic factual evaluator is installed.
- Grading requires exact question ID coverage and rejects duplicates, unknown IDs, missing answers and invalid option identifiers. Grades compare option IDs with the private key and do not truncate submissions. All-correct results skip the model call entirely.
- Tracker checks one observation per expected wrong-question ID and attaches the validated incorrect response, stem, concept and correct option from the grade. Inference and correction are limited to 30 words total. Observations have an explicit inferred status. A single choice is evidence of an answer, and the learner's underlying belief remains uncertain.

## Verification

Synthetic Ohm's law topics, quizzes, explanations and observations live in `apps/api/tests/conftest.py`. The simulated provider validates structured drafts through strict Pydantic JSON validation. Tests cover prompt isolation, output limits, complete assessment, key exclusion, invalid structures, bounded correction, cancellation and evidence matching.

| Check | Result |
| --- | --- |
| `uv sync --locked` | Passed with the existing lockfile. |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed. |
| `uv run --locked pytest -ra` | **96 passed in 67.46 seconds**. Includes 46 agent/domain tests and 50 Phase 1/2A regressions. Both SQLite and real PostgreSQL 18.7 ran migration and restart-recovery tests. |
| Staged path, secret and document link scan | Passed. The staged file list, credential patterns and documentation links were checked. |
| Live Gemini and factual accuracy | Deferred. Simulated responses establish code behavior and provide no live model or factual-quality evidence. |

## Files and readiness

Added the `classroom/domain` lesson and assessment models, the `classroom/agents` package with four agents and prompt contracts, and synthetic test fixtures and coverage. Updated README, architecture, roadmap, tasks, testing and security guidance. The dependency lock and frontend are unchanged.

Phase 2C can compose the agent interfaces after review and separate approval. The future graph must own durable workflow transitions and the timeout policy across agent calls. Future API composition must enforce authorization and use the learner projection. Before classroom use, verify live Gemini responses and use reviewed educational fixtures to assess factual quality and the effectiveness of the retest. Phase 2C has not started.
