# Phase 2E adaptive learning and targeted retesting

## Scope and regression baseline

Phase 2D was merged in PR #7. This branch starts from verified `origin/main` at `5711831`, which contains `8adb325` and the complete Phase 2D application tree. The development exception keeps live Gemini verification, educational accuracy evaluation and independent review open. [Phase 2D PR](https://github.com/knight384/AI-classroom-prototype-model-project/pull/7).

Before implementation, the complete existing suite passed in one run with **132 passed, 0 failed, 0 skipped** in 100.55 seconds. Both SQLite and real PostgreSQL 18.7 were enabled. The legacy checkpoint startup timeout remained at its Phase 2D value and both legacy cases passed.

## Adaptive cycle

```mermaid
flowchart TD
    Select[Select a reviewed topic] --> Recall[Validate and rank owned current-epoch evidence]
    Recall --> Context[Build a bounded versioned context]
    Context --> Teach[Teacher explains and addresses tentative misconceptions]
    Teach --> Quiz[Quiz Master builds one fresh retest when eligible]
    Teach --> Doubts[Classmate raises doubts]
    Quiz --> Join[Teacher answers doubts and graph pauses safely]
    Doubts --> Join
    Join --> Publish[Publish quiz and bind target atomically]
    Publish --> Accept[Accept answers and persist deterministic score]
    Accept --> Feedback[Run Tracker for wrong answers]
    Feedback --> Evaluate{Bound retest correct with open target?}
    Evaluate -->|Yes| Resolve[Resolve target and earlier same-concept evidence]
    Evaluate -->|No| Retain[Retain unresolved evidence]
    Resolve --> Complete[Finalize assessment and applicable observations]
    Retain --> Complete
    Complete -. next lesson .-> Select
```

## Curriculum and relevance

Catalog `cbse-physics-mvp-1` is a small, code-reviewed synthetic CBSE Class 9–10 physics subset. It covers electric circuits, Ohm's law, electric power and reflection of light as an unrelated example. Stable slugs identify electric current, voltage, resistance, Ohm's law, electric power and reflection. The catalog declares topic focus and one-hop concept links. Prerequisites are directed and related links are symmetric. Linked concepts become explicitly reviewed topic mappings eligible for assessment. The catalog does not cover the full CBSE syllabus. Register it explicitly with `AdaptiveClassroom.install_catalog()`.

Recall policy `ranked-recall-1` requires an unresolved observation owned by the learner in the current epoch, a finalized origin assessment, and a stored answer consistent with a wrong choice on the originating question. Rank focus matches first, then linked concepts. Within each tier order by observation creation time descending and UUID descending. Return at most three and select only the first as primary. No unrelated observation fills unused slots.

The typed context records the topic, bounded tentative notes, epoch, catalog and policy versions, and the primary observation and its prior stem and options. The creation transaction revalidates the owner, epoch, evidence and context text. No learner profile or whole past assessment enters the model prompt. Recovery of an existing private checkpoint uses its saved context, then rechecks evidence before publication.

## Generation, resolution, and safe views

- With no memory the Teacher uses its standard prompt. Adaptive prompt version 1.1 asks the Teacher to address prior notes as tentative and connect them naturally to the new concept. Prompt templates and the original word limits remain in effect.
- The Quiz Master receives one application-selected concept, with the prior stem and option text for novelty. The model receives neither the observation ID nor the original correct-option designation. The existing three-question default, four distinct options, fixed correct option and correction budget remain. Deterministic validation rejects wrong concept IDs, copied or near-duplicate stems, and copied option sets. Private IDs still follow Phase 2B's stable question-ID rule.
- The business publication transaction validates the target against owned evidence and binds it to the first question. This uses existing retest tables and needs no migration. Learner flags indicate personalization, evidence availability and retest presence without keys, observation IDs or thread addresses.
- Finalization checks deterministic grading, then resolves a correct bound retest only while its target remains open. It suppresses earlier unresolved evidence for that concept and current epoch through the retest submission's acceptance time. Newer evidence and wrong answers from the same accepted submission are preserved. Feedback that finishes late for covered older evidence is stored as resolved, so it cannot reappear in recall. Wrong retests can add new tentative evidence and leave the target unresolved. Unrelated correct answers cause no resolution. A target resolved in a different attempt receives no additional resolution credit.
- Retest effects, feedback and observation writes commit in one owner-scoped transaction after external calls. Resolution still uses the deterministic score when Tracker feedback fails. Completed adaptive results provide boolean retest, resolution and revision signals. These describe recorded evidence and imply no numerical mastery.
- Epoch invalidation and checkpoint cleanup use Phase 2D mechanisms. An outdated context cannot generate a new accepted business lesson or write new observations. Cleanup failures remain pending, and the score follows its separate retention policy.

## Verification

| Check | Result |
| --- | --- |
| Pre-change full suite | **132 passed in 100.55 seconds**, zero failures or skips. |
| `uv sync --locked`, Ruff lint and format | Passed with the existing lock. |
| Post-change full suite | **159 passed in 174.10 seconds**, zero failures or skips. All 132 previous cases and 27 adaptive cases passed on the final tree with real PostgreSQL 18.7 enabled. This includes migrations, independent-session concurrency, separate-process recovery regressions and adaptive checkpoint reopening on both savers. |
| Focused tests | An intermediate SQLite-focused run passed 13 cases. The PostgreSQL marker excluded 12 cases in that intermediate run. |
| Secret and document link scans | Passed for 101 staged paths, credential patterns, safe environment templates and relative documentation links. |
| Live Gemini, factual quality and outstanding review | Deferred under the approved exception. |

The two-lesson tests start with a synthetic missed current question in Ohm's law, then request electric power to exercise linked concept recall. Variants cover a correct retest, an incorrect one, unrelated reflection, and feedback failure. Additional tests exercise priority and stable ties, copied quizzes, owner and evidence validation, out-of-order and concurrent finalization, epoch clearing and checkpoint reopening.

## Limits and Phase 2F readiness

The catalog and recall policy are fixed and versioned. Changes to a registered topic's catalog version need an explicit data rollout. There is no adaptive difficulty, semantic retrieval, spaced repetition, mastery score, public API or new worker coordination. The novelty check cannot prove that questions are conceptually distinct or factual. A checkpoint missing before publication requires the original context to reconstruct a lesson with the same ID. If recall changed, a new lesson ID is needed. Cross-worker fencing and full erasure guarantees remain outside this stage.

Phase 2F can evaluate the two-lesson flow after review and separate approval. Live Gemini and independent educational review remain open. Phase 2F has not started.
