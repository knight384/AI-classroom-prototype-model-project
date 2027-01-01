# Phase 5G.7 · persistent character preferences

## Owner review

Conditional engineering handover only. The existing learner account now owns a versioned guide, text-only and narration profile. Choose a guide, Apply locally and explicitly Save preferences in Account menu. Reload to discard edits. Reset and Save to persist defaults. The account menu reports conflicts and missing voices. No automatic audio or educational generation.

Review migration 0024 before release. One graph worker per database remains mandatory. The complete suites recorded 366 backend, 48 standalone and 32 signed passes before a final mobile layout correction. Targeted reruns cover that correction. See the failure ledger and measured reload shift reduction below. No hosted result for this uncommitted diff.

T11 evidence remains conditional on manual accessibility, physical speech and cross-device review. Keep production artwork disabled and both anime collections inactive. Preserve qualified rights, independent educational accuracy, live services, timed accommodation, privacy, enrollment, distributed fencing, performance and Phase 4 handback including DV01–DV14. Production and real pilot NO-GO.

Retain the future complete rosters, security and quota backlog, secure uploads and decompression protections, notes, point summaries, maps and flowcharts, personalized paths, knowledge graphs, library search, daily planning, labs and mastery analytics. Preserve Waifu Study Club and 0toAI references. Phase 6A–6J needs separate approval. No final 5H, 5I or 6 work started.

## Evidence index

- [01 EXISTING CHARACTER PREFERENCE BASELINE](01_EXISTING_CHARACTER_PREFERENCE_BASELINE.md)
- [02 PREFERENCE PERSISTENCE ARCHITECTURE](02_PREFERENCE_PERSISTENCE_ARCHITECTURE.md)
- [03 VERSIONED CHARACTER PREFERENCE CONTRACTS](03_VERSIONED_CHARACTER_PREFERENCE_CONTRACTS.md)
- [04 ACCOUNT SCOPED STORAGE AND API IMPLEMENTATION](04_ACCOUNT_SCOPED_STORAGE_AND_API_IMPLEMENTATION.md)
- [05 SPEECH AND PRESENTATION PREFERENCES](05_SPEECH_AND_PRESENTATION_PREFERENCES.md)
- [06 AUTHENTICATED SESSION RESTORATION](06_AUTHENTICATED_SESSION_RESTORATION.md)
- [07 CONCURRENT UPDATES AND CONFLICT RESOLUTION](07_CONCURRENT_UPDATES_AND_CONFLICT_RESOLUTION.md)
- [08 CROSS SURFACE CHARACTER CONTINUITY](08_CROSS_SURFACE_CHARACTER_CONTINUITY.md)
- [09 MULTI COLLECTION AUTHORIZATION AND FALLBACK](09_MULTI_COLLECTION_AUTHORIZATION_AND_FALLBACK.md)
- [10 SECURITY AND LEARNER ISOLATION](10_SECURITY_AND_LEARNER_ISOLATION.md)
- [11 EDUCATIONAL AND EXAMINATION COMPATIBILITY](11_EDUCATIONAL_AND_EXAMINATION_COMPATIBILITY.md)
- [12 ACCESSIBILITY AND RESPONSIVE VERIFICATION](12_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md)
- [13 PERFORMANCE AND RESOURCE VERIFICATION](13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md)
- [14 FUNCTIONAL REGRESSION AND COMPATIBILITY REPORT](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md)
- [15 MANDATORY ACCEPTANCE TRACEABILITY MATRIX](15_MANDATORY_ACCEPTANCE_TRACEABILITY_MATRIX.md)
- [16 SKILL USAGE AND DEPENDENCY REVIEW](16_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md)
- [17 PHASE 5H FINAL ACCESSIBILITY HANDOVER](17_PHASE_5H_FINAL_ACCESSIBILITY_HANDOVER.md)
- [SCREENSHOT MANIFEST](SCREENSHOT_MANIFEST.md)

## Changed files and publication proposal

The 41 literal paths below are the complete inventory. Proposed PowerShell from project root, only after authorization and review. Literal path handling protects the Next.js catch-all segment. No staging performed.

```powershell
$files = @(
  'apps/api/classroom/http/classroom.py'
  'apps/api/classroom/storage/models.py'
  'apps/api/classroom/storage/preferences.py'
  'apps/api/migrations/versions/0024_presentation_preferences.py'
  'apps/api/openapi.json'
  'apps/api/tests/test_preferences.py'
  'apps/web/src/app/(workspace)/layout.tsx'
  'apps/web/src/app/account/page.tsx'
  'apps/web/src/app/api/classroom/[...segments]/route.ts'
  'apps/web/src/app/globals.css'
  'apps/web/src/components/workspace/guide-picker.tsx'
  'apps/web/src/components/workspace/preferences.tsx'
  'apps/web/src/components/workspace/shell.tsx'
  'apps/web/src/components/workspace/voice-controls.tsx'
  'apps/web/src/types/api.generated.ts'
  'apps/web/tests/browser/provider.mjs'
  'apps/web/tests/integration/preferences.spec.ts'
  'apps/web/tests/integration/tutor.spec.ts'
  'docs/PHASE_5_ACCEPTANCE_CRITERIA.md'
  'docs/PHASE_5_EXECUTION_STATUS.md'
  'docs/phase-5g7/01_EXISTING_CHARACTER_PREFERENCE_BASELINE.md'
  'docs/phase-5g7/02_PREFERENCE_PERSISTENCE_ARCHITECTURE.md'
  'docs/phase-5g7/03_VERSIONED_CHARACTER_PREFERENCE_CONTRACTS.md'
  'docs/phase-5g7/04_ACCOUNT_SCOPED_STORAGE_AND_API_IMPLEMENTATION.md'
  'docs/phase-5g7/05_SPEECH_AND_PRESENTATION_PREFERENCES.md'
  'docs/phase-5g7/06_AUTHENTICATED_SESSION_RESTORATION.md'
  'docs/phase-5g7/07_CONCURRENT_UPDATES_AND_CONFLICT_RESOLUTION.md'
  'docs/phase-5g7/08_CROSS_SURFACE_CHARACTER_CONTINUITY.md'
  'docs/phase-5g7/09_MULTI_COLLECTION_AUTHORIZATION_AND_FALLBACK.md'
  'docs/phase-5g7/10_SECURITY_AND_LEARNER_ISOLATION.md'
  'docs/phase-5g7/11_EDUCATIONAL_AND_EXAMINATION_COMPATIBILITY.md'
  'docs/phase-5g7/12_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md'
  'docs/phase-5g7/13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md'
  'docs/phase-5g7/14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md'
  'docs/phase-5g7/15_MANDATORY_ACCEPTANCE_TRACEABILITY_MATRIX.md'
  'docs/phase-5g7/16_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md'
  'docs/phase-5g7/17_PHASE_5H_FINAL_ACCESSIBILITY_HANDOVER.md'
  'docs/phase-5g7/PHASE_5G7_REPORT.md'
  'docs/phase-5g7/SCREENSHOT_MANIFEST.md'
  'infra/drill/recovery_case.py'
  'infra/drill/test_recovery.py'
)
git --literal-pathspecs add -- $files
git diff --cached --check
git diff --cached --stat
```

Suggested commit · `feat: persist learner guide and narration preferences with revision-safe restoration`
