# Mandatory traceability · Phase 5G.4

Before implementation, map brief sections to the existing [test plan](../PHASE_5_CHARACTER_TUTOR_TEST_PLAN.md). Preserve all prior evidence. Acceptance requires observed outcomes, not a role label alone.

| ID and brief | Requirement | Verification planned |
|---|---|---|
| G41 §1–2 | Clean merged baseline and scope | Git, Foundation, reference and decision review |
| G42 §3–4,11 | Seven registry identities, presentation separate from authority, inactive collections | Catalog parity, fallback, synthetic collections |
| G43 §5–6 | Preparation, Teacher, Classmate, questions, examples and J4 practice, Tracker and retest | Reader, switching, recovery, protected responses and replay |
| G44 §7,14 | Private tutor continuity, provenance, owner isolation and withdrawal | Signed accounts, source and speech checks |
| G45 §8 | J5 discussion, drafts, review, evidence and scheduling | Signed deck and backend tests |
| G46 §9 | J6 plan, timed isolation, recovery, submission, feedback | Exam tests, server clock and revision review |
| G47 §10,12–13 | Event states, session changes, accessible responsive presentation | Typed metadata, focus, motion, theme and text checks |
| G48 §15–18 | Skill, regression, performance and actual captures | Sequential suites, matched samples and screenshots |
| G49 §19–22 | Evidence, limitations, inventory and owner handover | Local checks, no subsequent work or publication |

## Final engineering review

Files under apps/web/src/components/workspace unless otherwise indicated. [Regression evidence](13_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) controls counts. Deterministic fixtures are synthetic. No live provider or independent educational acceptance.

| ID | Implementation and source | Evidence and observed result | Disposition and limitation |
|---|---|---|---|
| G41 | [Baseline](01_EXISTING_CLASSROOM_CHARACTER_BASELINE.md) | Local refs and merge parents matched, hosted base green | Verified baseline only |
| G42 | guide-line.tsx consumes guide-picker.tsx and generated catalog | Seven switches in one signed attempt. API test_collections.py covers generated parity, invalid IDs, synthetic scale and revoked grants | Original-only verified. No external release |
| G43 | content.tsx, lesson-reader.tsx, assessment.tsx, existing assessment-results.tsx | guides.spec.ts held a read and switched twice. Signed classroom.spec.ts exercised speakers, board, lost acknowledgement and adaptive feedback. Mobile submission count one | Presentation implemented. Provider latency and live pedagogy unverified |
| G44 | Existing tutor-workspace.tsx and study workflows unchanged | Signed tutor, study, notes, guide-session cases passed, including logout and withdrawal | Local signed scope verified. No cross-device or live-service guarantee |
| G45 | revision-summary.tsx, deck-review.tsx, card-generation.tsx, exam-plan.tsx | Signed draft accept/reject, reveal and single rating, planning and backend review tests | Presentation implemented. No new generated perspectives. Existing lesson questions only |
| G46 | mock-exams.tsx, exam-goals.tsx | Signed resumption and grading passed. Seven-guide probe observed zero writes, same deadline and questions, no score | Verified sampled timed boundary. No accommodation implementation, full malicious-clock matrix not repeated |
| G47 | [Event mapping](04_CHARACTER_PRESENTATION_AND_STATE_INTEGRATION.md) and existing shell | Pending, interrupted, text-only, focus, responsive and dark captures and tests | Implemented with sampled coverage. Device and AT review open |
| G48 | [Measurements](12_PERFORMANCE_AND_RESOURCE_VERIFICATION.md), [manifest](SCREENSHOT_MANIFEST.md) | Local production probes and suites, initial locator failure retained | Local evidence only. Full 5I open |
| G49 | [Handover](16_PHASE_5G5_IMPLEMENTATION_HANDOVER.md) and tracker | Local file checks and inventory | Owner review. No publication or later milestone |

Brief §16 mapping: 1 and 18 → G42, 2–9 and 14–15 → G43, 10–11 → G45, 12–13 → G46, 16–17 and 19 → G44, 20 → G47. Role projection is presentation-only. Unsupported dialogue generation would require separate design approval. No new mandatory runtime extension inferred.
