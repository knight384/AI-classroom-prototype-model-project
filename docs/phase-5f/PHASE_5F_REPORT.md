# Phase 5F owner review

Based on PR #43 at 3be9f53. Prior hosted 357 backend, 43 standalone and 19 signed passes belong to 5E. Local 5F work remains uncommitted. F03 now explains goal prerequisites and supports curriculum retry without discarding the form. Deck search, source confirmation, keyboard review, study checklist and timed result changes use the existing authorized contracts.

The complete backend run passed 359 tests on SQLite and disposable PostgreSQL (1,438.24 s, exit 0). Standalone Chromium passed 43 (329.32 s). The first full signed run passed 17 of 20 (648.522 s, exit 1). CSV import missed account readiness within 5 s, the real worker scenario exceeded 90 s and the lesson whiteboard source link was absent at 5 s. Failure traces include a 4,722 ms login response, a submission accepted with 202 and a visual creation accepted with 202 in 2,091 ms followed by polling. Those responses do not establish readiness or causality. Backend testing overlapped the failing run. Host contention is plausible but unproven. Keep traces private.

A separate signed diagnostic passed (6.199 s, exit 0). With revision requests gated, the mobile deck anchor moved 280 px when totals arrived. Reserving space reduced displacement to 14 px. Only the loading marker and narrow-screen space reservation changed after the initial browser run. Final production build, ESLint and TypeScript exited 0.

The final signed subset passed all 13 tests in 110.187 s (exit 0), including the three earlier failures, with fresh fixtures and unchanged deadlines. These overlapping results cannot be added to the complete run.

Final repeat: all 20 signed integration cases passed on a fresh fixture after profiling (exit 0, 185.733 s). The local functional inventory totals 422 distinct passes across the complete runs. The 43 standalone passes preceded the mobile reservation. No hosted verification of this working tree.

Across 120 pairs per build (both harnesses exit 0), all six candidate cells met p75 LCP and navigation targets. The slowest p75 load was 964.1 ms. Every mobile route still had individual loads above 1,000 ms. Mobile goals reached 1,475.9 ms p95 warm despite a 320.8 ms p75. Recheck tails in 5I including browser scheduling, gateway time and rendering under controlled load. Initial compressed JS grew by 755, 592 and 447 bytes for cards, goals and mocks respectively. Early mobile card shift dropped from 0.1517 to 0.0025 at p75. The controlled geometry test supports a layout effect. Host load differed across runs and broad speedups cannot be attributed to UI changes alone. Keep populated journeys, full CLS, INP, retained heap and physical devices open.

Performance acceptance remains open. Preserve the earlier 5D and 5E handover, all DV01–DV14 checks, Phase 4 handback and one graph worker per database. Production and real pilots remain NO-GO. Stop before 5G.3.

## Review materials

- [01 EXISTING REVISION AND EXAMINATION BASELINE AUDIT](01_EXISTING_REVISION_AND_EXAMINATION_BASELINE_AUDIT.md)
- [02 REVISION WORKSPACE ARCHITECTURE](02_REVISION_WORKSPACE_ARCHITECTURE.md)
- [03 EXAMINATION GOALS AND F03 REMEDIATION](03_EXAMINATION_GOALS_AND_F03_REMEDIATION.md)
- [04 FLASHCARD DECK MANAGEMENT](04_FLASHCARD_DECK_MANAGEMENT.md)
- [05 GENERATED FLASHCARD DRAFT EXPERIENCE](05_GENERATED_FLASHCARD_DRAFT_EXPERIENCE.md)
- [06 FSRS REVIEW AND SCHEDULING VERIFICATION](06_FSRS_REVIEW_AND_SCHEDULING_VERIFICATION.md)
- [07 INTELLIGENT REVISION PLANNER](07_INTELLIGENT_REVISION_PLANNER.md)
- [08 PRACTICE AND TIMED EXAMINATION EXPERIENCE](08_PRACTICE_AND_TIMED_EXAMINATION_EXPERIENCE.md)
- [09 EXAMINATION RESULTS AND MISTAKE ANALYSIS](09_EXAMINATION_RESULTS_AND_MISTAKE_ANALYSIS.md)
- [10 CHARACTER COMPATIBILITY AND EDUCATIONAL BOUNDARIES](10_CHARACTER_COMPATIBILITY_AND_EDUCATIONAL_BOUNDARIES.md)
- [11 SECURITY AND LEARNER ISOLATION](11_SECURITY_AND_LEARNER_ISOLATION.md)
- [12 ACCESSIBILITY AND RESPONSIVE VERIFICATION](12_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md)
- [13 FRONTEND PERFORMANCE REPORT](13_FRONTEND_PERFORMANCE_REPORT.md)
- [14 FUNCTIONAL REGRESSION AND COMPATIBILITY REPORT](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md)
- [15 SKILL USAGE AND DEPENDENCY REVIEW](15_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md)
- [16 PHASE 5G3 IMPLEMENTATION HANDOVER](16_PHASE_5G3_IMPLEMENTATION_HANDOVER.md)
- [SCREENSHOT MANIFEST](SCREENSHOT_MANIFEST.md)

## Change boundary

Web workspace components card-generation, deck-review, exam-goals, exam-plan, flashcard-workspace, mock-exams and revision-summary, the global stylesheet, signed classroom/decks/exams/mock-exams scenarios, API test_card_reviews, these reports and the two Phase 5 tracking documents. No provider, database, scheduling engine, grading or API contract change. No new dependency.

Suggested commit after owner review — feat: guide exam planning and make flashcard reviews and timed results accessible
