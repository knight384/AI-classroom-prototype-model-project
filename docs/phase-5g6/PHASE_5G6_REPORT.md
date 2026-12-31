# Phase 5G.6 engineering report

## Owner decision

Review only. No publication, deployment, real learners or subsequent work. [Baseline](01_EXISTING_SPEECH_AND_NARRATION_BASELINE.md) PR #48. The new work is local. The earlier workflow is not evidence for this diff.

## What changed

The shared [speech lifecycle](06_SPEECH_LIFECYCLE_AND_CANCELLATION_SAFEGUARDS.md) now supports local voice choice, pace, volume, pause, resume and replay with [seven prosody profiles](03_CHARACTER_VOICE_PROFILE_CONTRACTS.md). Use Account menu to adjust settings and activate a visible Read button. Teacher and Classmate passages, worked steps, grounded answers, flashcard recall, revision, study plans and completed exam feedback share the same bounded session. Timed exams exclude read-aloud assistance. [Dictation](07_MICROPHONE_PERMISSION_AND_FALLBACK_POLICY.md) requires explicit transcript review and separate submission. No new inference, server commands, packages, data model or changes to agent prompts.

[Event-driven stills](05_AUDIO_DRIVEN_EXPRESSION_STATE_INTEGRATION.md) react to native lifecycle signals. Testing used synthetic events and geometric images only. The empty production release retains labels and existing role graphics. No acoustic, phoneme or amplitude guarantee. Keep [source withdrawal limits](10_DOCUMENT_AUTHORIZATION_AND_SOURCE_WITHDRAWAL.md) and [rights restrictions](11_MULTI_COLLECTION_VOICE_AUTHORIZATION.md) visible.

## Review evidence

Final complete regression runs passed 362 backend, 48 standalone Chromium and 27 signed Chromium cases (437 total, exit 0 each). Counts exclude focused and historical runs. T10 is conditional on device and manual evidence.

[Regression ledger](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) · [T10 matrix](15_T10_MANDATORY_ACCEPTANCE_TRACEABILITY.md) · [screenshot inventory](SCREENSHOT_MANIFEST.md) · [performance](13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) · [manual checks](12_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md)

Release blocked. Investigate the recorded Windows process exit independently. Require physical verification, qualified rights review, manual accessibility, sustained performance, hosted checks and [deferred verification](../DEFERRED_VERIFICATION_REGISTER.md). Keep DV01–DV14 open and one graph worker per database. Production and real pilot NO-GO. [5G.7 handover](17_PHASE_5G7_IMPLEMENTATION_HANDOVER.md) is planning only.

Suggested commit message — `feat: integrate opt-in character narration and guard speech session ownership`

## Complete local file inventory

- apps/web/src/components/workspace/deck-review.tsx
- apps/web/src/components/workspace/exam-plan.tsx
- apps/web/src/components/workspace/lesson-board.tsx
- apps/web/src/components/workspace/lesson-reader.tsx
- apps/web/src/components/workspace/mock-exams.tsx
- apps/web/src/components/workspace/revision-summary.tsx
- apps/web/src/components/workspace/shell.tsx
- apps/web/src/components/workspace/tutor-workspace.tsx
- apps/web/src/components/workspace/visual-workspace.tsx
- apps/web/src/components/workspace/voice-controls.tsx
- apps/web/src/lib/voice.ts
- apps/web/tests/browser/assessment.spec.ts
- apps/web/tests/integration/mock-exams.spec.ts
- apps/web/tests/integration/speech.spec.ts
- docs/PHASE_5_ACCEPTANCE_CRITERIA.md
- docs/PHASE_5_EXECUTION_STATUS.md
- docs/phase-5g6/01_EXISTING_SPEECH_AND_NARRATION_BASELINE.md
- docs/phase-5g6/02_CHARACTER_SPEECH_INTEGRATION_ARCHITECTURE.md
- docs/phase-5g6/03_CHARACTER_VOICE_PROFILE_CONTRACTS.md
- docs/phase-5g6/04_SPEECH_SYNTHESIS_AND_PLAYBACK_IMPLEMENTATION.md
- docs/phase-5g6/05_AUDIO_DRIVEN_EXPRESSION_STATE_INTEGRATION.md
- docs/phase-5g6/06_SPEECH_LIFECYCLE_AND_CANCELLATION_SAFEGUARDS.md
- docs/phase-5g6/07_MICROPHONE_PERMISSION_AND_FALLBACK_POLICY.md
- docs/phase-5g6/08_CLASSROOM_AND_PRIVATE_TUTOR_NARRATION.md
- docs/phase-5g6/09_FLASHCARD_REVISION_AND_EXAMINATION_COMPATIBILITY.md
- docs/phase-5g6/10_DOCUMENT_AUTHORIZATION_AND_SOURCE_WITHDRAWAL.md
- docs/phase-5g6/11_MULTI_COLLECTION_VOICE_AUTHORIZATION.md
- docs/phase-5g6/12_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md
- docs/phase-5g6/13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md
- docs/phase-5g6/14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md
- docs/phase-5g6/15_T10_MANDATORY_ACCEPTANCE_TRACEABILITY.md
- docs/phase-5g6/16_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md
- docs/phase-5g6/17_PHASE_5G7_IMPLEMENTATION_HANDOVER.md
- docs/phase-5g6/PHASE_5G6_REPORT.md
- docs/phase-5g6/SCREENSHOT_MANIFEST.md
