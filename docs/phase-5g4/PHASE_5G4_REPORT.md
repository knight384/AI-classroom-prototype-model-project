# Phase 5G4 Report

**Local engineering checkpoint. Recommend draft PR preparation after owner review.** No staged changes, release approval or later milestone. [Baseline](01_EXISTING_CLASSROOM_CHARACTER_BASELINE.md) f43cb33, branch feature/phase-5-ui-ux-excellence.

The current guide is separate from the canonical speaker. Changing guides reprojects preparation, lesson, comparison, board, practice, Tracker review, drafts, spaced review, study plans and exams. It never rewrites source evidence or claims a new generated perspective. Active mock guidance is paused. Tutor attribution, retrieval, prompts, graph, memory, FSRS, grading, timing, receipts and owner authorization are unchanged. See [architecture](02_CLASSROOM_CHARACTER_INTEGRATION_ARCHITECTURE.md) and [state mapping](04_CHARACTER_PRESENTATION_AND_STATE_INTEGRATION.md).

[Regression](13_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md): 362 backend + 45 browser + 24 signed = 431 passes, exit 0 each. Initial focused selector failure fixed and retained. [Resource samples](12_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) ranged from +255 to +541 compressed bytes. [Accessibility](11_RESPONSIVE_DESIGN_AND_ACCESSIBILITY.md) and [screenshots](SCREENSHOT_MANIFEST.md) are local evidence. [Skill review](15_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md) records fixing-accessibility and no new dependency.

[Requirement disposition](14_MANDATORY_ACCEPTANCE_TRACEABILITY_MATRIX.md) and [handover](16_PHASE_5G5_IMPLEMENTATION_HANDOVER.md) govern outstanding items. No claim of hosted CI on this change, live model adherence, independent educational verification, complete device or accessibility acceptance, external rights or full performance acceptance. DV01–DV14 and Phase 4 handback remain open. Production and real pilot NO-GO.

## Changed files

- apps/web/src/components/workspace/guide-line.tsx
- apps/web/src/components/workspace/assessment.tsx
- apps/web/src/components/workspace/card-generation.tsx
- apps/web/src/components/workspace/content.tsx
- apps/web/src/components/workspace/deck-review.tsx
- apps/web/src/components/workspace/exam-goals.tsx
- apps/web/src/components/workspace/exam-plan.tsx
- apps/web/src/components/workspace/lesson-reader.tsx
- apps/web/src/components/workspace/mock-exams.tsx
- apps/web/src/components/workspace/revision-summary.tsx
- apps/web/src/components/workspace/study-home.tsx
- apps/web/tests/browser/assessment.spec.ts
- apps/web/tests/browser/guides.spec.ts
- apps/web/tests/integration/classroom.spec.ts
- apps/web/tests/integration/decks.spec.ts
- apps/web/tests/integration/exams.spec.ts
- apps/web/tests/integration/mock-exams.spec.ts

Updated docs/PHASE_5_EXECUTION_STATUS.md and docs/PHASE_5_ACCEPTANCE_CRITERIA.md. Added this report and the following documents in docs/phase-5g4.

- [01_EXISTING_CLASSROOM_CHARACTER_BASELINE](01_EXISTING_CLASSROOM_CHARACTER_BASELINE.md)
- [02_CLASSROOM_CHARACTER_INTEGRATION_ARCHITECTURE](02_CLASSROOM_CHARACTER_INTEGRATION_ARCHITECTURE.md)
- [03_CANONICAL_EDUCATIONAL_ROLE_PRESERVATION](03_CANONICAL_EDUCATIONAL_ROLE_PRESERVATION.md)
- [04_CHARACTER_PRESENTATION_AND_STATE_INTEGRATION](04_CHARACTER_PRESENTATION_AND_STATE_INTEGRATION.md)
- [05_CLASSROOM_DISCUSSION_AND_LEARNING_EXPERIENCE](05_CLASSROOM_DISCUSSION_AND_LEARNING_EXPERIENCE.md)
- [06_DOCUMENT_GROUNDING_AND_STUDY_CONTINUITY](06_DOCUMENT_GROUNDING_AND_STUDY_CONTINUITY.md)
- [07_FLASHCARD_AND_REVISION_CHARACTER_INTEGRATION](07_FLASHCARD_AND_REVISION_CHARACTER_INTEGRATION.md)
- [08_EXAMINATION_CHARACTER_INTEGRATION](08_EXAMINATION_CHARACTER_INTEGRATION.md)
- [09_MULTI_COLLECTION_COMPATIBILITY_AND_AUTHORIZATION](09_MULTI_COLLECTION_COMPATIBILITY_AND_AUTHORIZATION.md)
- [10_SECURITY_AND_LEARNER_ISOLATION](10_SECURITY_AND_LEARNER_ISOLATION.md)
- [11_RESPONSIVE_DESIGN_AND_ACCESSIBILITY](11_RESPONSIVE_DESIGN_AND_ACCESSIBILITY.md)
- [12_PERFORMANCE_AND_RESOURCE_VERIFICATION](12_PERFORMANCE_AND_RESOURCE_VERIFICATION.md)
- [13_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT](13_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md)
- [14_MANDATORY_ACCEPTANCE_TRACEABILITY_MATRIX](14_MANDATORY_ACCEPTANCE_TRACEABILITY_MATRIX.md)
- [15_SKILL_USAGE_AND_DEPENDENCY_REVIEW](15_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md)
- [16_PHASE_5G5_IMPLEMENTATION_HANDOVER](16_PHASE_5G5_IMPLEMENTATION_HANDOVER.md)
- [SCREENSHOT_MANIFEST](SCREENSHOT_MANIFEST.md)

Suggested commit message: feat: separate classroom guide presentation from educational roles across learning and review
