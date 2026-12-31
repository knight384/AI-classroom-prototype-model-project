# Phase 5H engineering review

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
