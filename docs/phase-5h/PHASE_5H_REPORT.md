# Phase 5H engineering review

## Examination timing · owner review checkpoint

**Focused cross-engine evidence.** The signed adjusted timing case passed in WebKit (1, exit 0) and host Firefox (1, exit 0). The initial sandbox Firefox attempt failed at launch before navigation (1 failed, exit 1, InstallerPrefs registry error followed by process exit 3221225477). The same case ran unchanged on the host. These checks overlap Chromium coverage and do not establish full engine or device acceptance.

**456 local regression passes** on 8007e97 plus the preserved working tree. Backend 371 (SQLite and PostgreSQL), standalone Chromium 49 and signed Chromium 36. All three exited 0 with no failures or skips. One browser worker, sequential suites, synthetic learners and loopback services. Preserve the historical 448 and all unsuccessful runs separately.

**Implementation complete. H10 locally verified, conditional accessibility acceptance.** Every eligible learner can change the 15-minute default before starting, up to 150 minutes with adjusted timing. Standard timing remains 5–90. No medical information is requested. Practice links are separate. The server fixes the clock and seals answers until submission or expiry. The [timing design](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) explains the versioned requests, unchanged legacy digest and rollback constraint. Existing setup JSON and timestamps suffice, so there is no migration or new dependency.

The [test ledger](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) records failures and corrections. The [screenshot register](SCREENSHOT_MANIFEST.md) covers the light selector, dark confirmation and active adjusted attempt. Preserve the earlier 448 complete passes separately.

**Review limits.** Check native assistive technology, sustained timer announcements, physical touch and zoom, contrast and all remaining [T12 coverage](02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md). Keep the 1.18 MB observed heap increase for controlled Phase 5I follow-up. No leak diagnosis. Keep original artwork admission and both anime collections disabled pending permissions. Preserve live verification, independent educational review, privacy, enrollment, one graph worker per database, distributed fencing, Phase 4 handback and DV01–DV14. No production or real pilot. No next phase started.

Suggested commit · `feat: add accessible server-timed mock exam adjustments and preserve learner focus`

### Current inventory · 36 modified files

The original 28 paths remain in the earlier inventory below. The preference integration test also confirms the new start dialog. Eight additional paths changed in this pass.

- `apps/api/classroom/http/mock_exams.py`
- `apps/api/classroom/storage/mock_exams.py`
- `apps/api/openapi.json`
- `apps/api/tests/test_mock_exams.py`
- `apps/web/src/app/api/classroom/[...segments]/route.ts`
- `apps/web/src/components/workspace/mock-exams.tsx`
- `apps/web/src/types/api.generated.ts`
- `apps/web/tests/integration/mock-exams.spec.ts`

## Historical review before timing implementation

## Final accessibility review · 8007e97 plus working tree

**Owner decision pending.** Local engineering corrections and regression verification complete. Full accessibility acceptance remains open. Earlier H evidence below is historical. No staging, publication, release or next milestone.

* Fixed invisible catalog selection, added a reversible confirmation step for defaults, and corrected WebKit dismissal before Save. See [finding register](16_ACCESSIBILITY_FINDINGS_AND_REMEDIATION_REGISTER.md) and [keyboard behavior](04_KEYBOARD_NAVIGATION_AND_FOCUS_MANAGEMENT.md).
* [Regression](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) passed 366 backend, 49 standalone Chromium and 33 signed integrations, each process exit 0. Total 448, no reported skips. Separate from 446 historical passes, exploratory failures and overlapping probes.
* [Reflow](03_RESPONSIVE_LAYOUT_AND_REFLOW_REMEDIATION.md) covered 432 observations and targeted native zoom. [Independent engines](12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md) verified settings on Firefox and WebKit. [Screenshots](SCREENSHOT_MANIFEST.md) are isolated. [Performance](14_FRONTEND_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) shows +340 compressed B, reload shift sum 0.021 and a rising repeated-navigation heap sample.
* [H01–14 matrix](02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md) and T12 remain conditional. Review the [proposed separate adjustment](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) before implementation. Standard range 5–90 remains unchanged. Require physical input, AT, contrast, real audio and end-to-end manual acceptance. No claim of WCAG conformance.
* [5I handover](18_PHASE_5I_IMPLEMENTATION_HANDOVER.md) is for later approval only. Preserve rights restrictions, live service, educational, privacy, enrollment, checkpoint fencing, Phase 4 handback and DV01–DV14. Keep one graph worker per database. Production and real pilot NO-GO.

Suggested commit · `fix: preserve accessible guide selection and account actions across browsers`

### Changed files

- `apps/web/src/components/workspace/guide-picker.tsx`
- `apps/web/src/components/workspace/preferences.tsx`
- `apps/web/src/components/workspace/shell.tsx`
- `apps/web/tests/browser/guides.spec.ts`
- `apps/web/tests/integration/preferences.spec.ts`
- `docs/PHASE_5_ACCEPTANCE_CRITERIA.md`
- `docs/PHASE_5_EXECUTION_STATUS.md`
- `docs/phase-5h/01_CURRENT_APPLICATION_ACCESSIBILITY_BASELINE.md`
- `docs/phase-5h/02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md`
- `docs/phase-5h/03_RESPONSIVE_LAYOUT_AND_REFLOW_REMEDIATION.md`
- `docs/phase-5h/04_KEYBOARD_NAVIGATION_AND_FOCUS_MANAGEMENT.md`
- `docs/phase-5h/05_SCREEN_READER_AND_SEMANTIC_ACCESSIBILITY.md`
- `docs/phase-5h/06_VISUAL_CONTRAST_AND_DESIGN_CONSISTENCY.md`
- `docs/phase-5h/07_CHARACTER_TUTOR_ACCESSIBILITY.md`
- `docs/phase-5h/08_DOCUMENT_READER_AND_STUDY_WORKSPACE_ACCESSIBILITY.md`
- `docs/phase-5h/09_INTERACTIVE_WHITEBOARD_ACCESSIBILITY.md`
- `docs/phase-5h/10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY.md`
- `docs/phase-5h/11_REDUCED_MOTION_AND_NARRATION_ACCESSIBILITY.md`
- `docs/phase-5h/12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md`
- `docs/phase-5h/13_SECURITY_AND_EDUCATIONAL_CONTINUITY.md`
- `docs/phase-5h/14_FRONTEND_PERFORMANCE_AND_RESOURCE_VERIFICATION.md`
- `docs/phase-5h/15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md`
- `docs/phase-5h/16_ACCESSIBILITY_FINDINGS_AND_REMEDIATION_REGISTER.md`
- `docs/phase-5h/17_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md`
- `docs/phase-5h/18_PHASE_5I_IMPLEMENTATION_HANDOVER.md`
- `docs/phase-5h/21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md`
- `docs/phase-5h/PHASE_5H_REPORT.md`
- `docs/phase-5h/SCREENSHOT_MANIFEST.md`

## Historical evidence

**Owner review only. Hold publication pending review of timing and regression evidence.** Draft engineering review is appropriate with explicit open issues. No merge recommendation, WCAG certification or release acceptance. Production and real pilot NO-GO.

The [baseline](01_CURRENT_APPLICATION_ACCESSIBILITY_BASELINE.md) was the clean PR #45 merge f14a2bf. The [matrix](02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md) maps the brief to implementation and remaining gaps. Narrow guide dialogs now scroll as one surface, paging restores a concrete radio target, tutor completion has a short status, board steps and mock questions receive updated focus, and timed submissions expose milestones and confirmation context. See [findings](16_ACCESSIBILITY_FINDINGS_AND_REMEDIATION_REGISTER.md) and [captures](SCREENSHOT_MANIFEST.md).

Before and after, 153 observations each stayed within page width. Login passed 200% and 400% browser zoom. Chrome and Edge passed sampled touch and keyboard interaction after an Edge launch failure. DOM and tree checks do not verify spoken output. [Device protocol](12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md) covers the outstanding physical, AT and browser gaps. [Exam timing](10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY.md) remains a failed adjustment criterion. Owner approved separate design review only. No server clock changes.

[Regression evidence](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) shows 362 backend and 44 standalone passes, 23 signed passes and one source-link timeout. That case passed separately. The original failure is unresolved. [Production samples](14_FRONTEND_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) added 93 and 173 compressed bytes. Preserve prior performance obligations in the [handover](18_PHASE_5I_IMPLEMENTATION_HANDOVER.md). No 5I work started. One graph worker per database. DV01–DV14 and Phase 4 handback remain open.

## Inventory

- apps/web/src/app/globals.css
- apps/web/src/components/workspace/guide-picker.tsx
- apps/web/src/components/workspace/mock-exams.tsx
- apps/web/src/components/workspace/tutor-workspace.tsx
- apps/web/src/components/workspace/visual-workspace.tsx
- apps/web/tests/browser/design-system.spec.ts
- apps/web/tests/integration/mock-exams.spec.ts
- apps/web/tests/integration/tutor.spec.ts
- apps/web/tests/integration/visuals.spec.ts
- docs/PHASE_5_ACCEPTANCE_CRITERIA.md
- docs/PHASE_5_EXECUTION_STATUS.md

Plus 20 new files under docs/phase-5h, indexed below. No backend, dependency or deployment changes. Used fixing-accessibility for semantic and keyboard review.

- [01_CURRENT_APPLICATION_ACCESSIBILITY_BASELINE](01_CURRENT_APPLICATION_ACCESSIBILITY_BASELINE.md)
- [02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX](02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md)
- [03_RESPONSIVE_LAYOUT_AND_REFLOW_REMEDIATION](03_RESPONSIVE_LAYOUT_AND_REFLOW_REMEDIATION.md)
- [04_KEYBOARD_NAVIGATION_AND_FOCUS_MANAGEMENT](04_KEYBOARD_NAVIGATION_AND_FOCUS_MANAGEMENT.md)
- [05_SCREEN_READER_AND_SEMANTIC_ACCESSIBILITY](05_SCREEN_READER_AND_SEMANTIC_ACCESSIBILITY.md)
- [06_VISUAL_CONTRAST_AND_DESIGN_CONSISTENCY](06_VISUAL_CONTRAST_AND_DESIGN_CONSISTENCY.md)
- [07_CHARACTER_TUTOR_ACCESSIBILITY](07_CHARACTER_TUTOR_ACCESSIBILITY.md)
- [08_DOCUMENT_READER_AND_STUDY_WORKSPACE_ACCESSIBILITY](08_DOCUMENT_READER_AND_STUDY_WORKSPACE_ACCESSIBILITY.md)
- [09_INTERACTIVE_WHITEBOARD_ACCESSIBILITY](09_INTERACTIVE_WHITEBOARD_ACCESSIBILITY.md)
- [10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY](10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY.md)
- [11_REDUCED_MOTION_AND_NARRATION_ACCESSIBILITY](11_REDUCED_MOTION_AND_NARRATION_ACCESSIBILITY.md)
- [12_CROSS_BROWSER_AND_DEVICE_VERIFICATION](12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md)
- [13_SECURITY_AND_EDUCATIONAL_CONTINUITY](13_SECURITY_AND_EDUCATIONAL_CONTINUITY.md)
- [14_FRONTEND_PERFORMANCE_AND_RESOURCE_VERIFICATION](14_FRONTEND_PERFORMANCE_AND_RESOURCE_VERIFICATION.md)
- [15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md)
- [16_ACCESSIBILITY_FINDINGS_AND_REMEDIATION_REGISTER](16_ACCESSIBILITY_FINDINGS_AND_REMEDIATION_REGISTER.md)
- [17_SKILL_USAGE_AND_DEPENDENCY_REVIEW](17_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md)
- [18_PHASE_5I_IMPLEMENTATION_HANDOVER](18_PHASE_5I_IMPLEMENTATION_HANDOVER.md)
- [SCREENSHOT_MANIFEST](SCREENSHOT_MANIFEST.md)

Suggested commit message: fix: improve accessible guide navigation, tutor feedback, board steps and exam focus

## Phase 5H conditional closeout · latest disposition

Owner review only. One controlled signed rerun passed 22/24 (exit 1), including the previously failing source-link case. A premature goal-preview assertion was corrected in apps/web/tests/integration/exams.spec.ts. Goal and timed mock passed together (exit 0). The cited-page tutor timeout passed separately (exit 0), cause unresolved. Keep original 23/24 failure, isolated pass and all earlier results separate. No clean full-suite claim. No runtime changes during closeout.

The [regression record](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) and [acceptance matrix](02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md) govern this checkpoint. [Timing design](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) only, 5–90 minutes unchanged. Screen readers, devices, Firefox, WebKit, comprehensive WCAG and performance remain open. Follow the [reconciled sequence](18_PHASE_5I_IMPLEMENTATION_HANDOVER.md) after owner review: 5G.4 Classroom → 5G.5 Expressions → 5G.6 Speech → 5G.7 Continuity → complete 5H Accessibility → 5I Verification.

Inventory amendment: add the exam-goal integration spec above and document 21 to the original inventory. Total 12 tracked modifications and 21 new documents. This pass updated reports 02, 10, 15, 18, the engineering report and execution tracker. No new product functionality. Conditional draft review only after owner approval with failures disclosed. Hold merge for clean signed CI and explicit disposition of open issues. Production and real pilot NO-GO.

Suggested commit message: fix: improve accessible learning controls and verify saved exam goals before preview
