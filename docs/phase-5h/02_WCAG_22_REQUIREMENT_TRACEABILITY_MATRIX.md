# Phase 5H requirements and audit protocol

## H10 · updated disposition

**Focused cross-engine evidence.** The signed adjusted timing case passed in WebKit (1, exit 0) and host Firefox (1, exit 0). The initial sandbox Firefox attempt failed at launch before navigation (1 failed, exit 1, InstallerPrefs registry error followed by process exit 3221225477). The same case ran unchanged on the host. These checks overlap Chromium coverage and do not establish full engine or device acceptance.

**Implemented and locally verified, partial acceptance.** [WCAG 2.2.1 Adjust](https://www.w3.org/TR/WCAG22/#timing-adjustable) requires the user to adjust the limit before encountering it over a wide range reaching at least ten times the default. The [policy](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) offers every whole minute from 5 through 150 before the 15-minute default clock can begin. A changed default of 20 reaches 200. There is no reliance on practice equivalence, a timing exception or an extension after start.

Signed Chromium checked keyboard selection, inline invalid state, confirmation cancellation and restored focus, 200% root text at 390 CSS pixels, start, saved deadline and resume with an altered client clock. Server tests cover boundary validation, authorization, sealed answers, restart and expiry. Manual assistive technology, actual touch, native zoom, long-session announcements and all other applicable time limits still require review. T12 and comprehensive WCAG acceptance remain open.

## Historical record before the timing implementation

Defined before remediation. Use the [W3C WCAG 2.2 Recommendation](https://www.w3.org/TR/WCAG22/) as the normative source. These checks target Level A and AA, without declaring conformance.

| ID · brief | Criterion and original learner outcome | Planned verification |
|---|---|---|
| H01 · 1–4 | Discover routes, auth variants, current defects and baseline | Source inventory, real signed browser and previous F01–12 register |
| H02 · 5,8 | 1.4.4/10/12, 1.3.4. Preserve controls at 320 CSS px, 200% text and text spacing, both orientations | Six widths, short landscape, text stress, zoom and populated journeys |
| H03 · 6 | 2.1.1/2, 2.4.1/3/7/11, 2.5.8. Keyboard access, target spacing, unobscured focus and return | Tab, Escape, skip, dialogs, pointer and geometry checks |
| H04 · 7 | 1.3.1, 3.3.1–3, 4.1.2/3. Names, relationships, errors and concise result status | Chromium tree, forms, live regions, manual AT separately |
| H05 · 8 | 1.4.1/3/11. Text ≥4.5:1 (large ≥3), required component boundaries ≥3, alternatives to color | Both themes, focus and contrast tests |
| H06 · 9 | Seven guides, nine approaches, attribution, source controls and Stop waiting | Tutor and guide workflows, no unintended requests |
| H07 · 10 | Authorized files, reading, selection, citations, private notes and recovery | Signed study scenarios and code inspection |
| H08 · 11 | 1.1.1, 2.5.7. Text alternatives and controllable diagrams, equations and panning | Reviewed board and worked examples |
| H09 · 12 | Recall, draft review, goal planning and saved progress | Signed cards and planning |
| H10 · 12 | 2.2.1. Timed exam visibility, announcements, expiry, receipt and recovery | Server timing audit and signed mock |
| H11 · 13 | 1.4.2, 2.2.2. Reduced motion, user-driven audio, withdrawal and text | Synthetic playback and motion checks |
| H12 · 14 | Owner isolation, scoring, memory, source and replay boundaries | API and signed regression |
| H13 · 15–16 | Tools, browser and physical coverage | Installed capabilities and separate manual evidence |
| H14 · 17–19 | Regression, overhead, real screenshots | Sequential suites, production probe and capture register |
| H15 · 20–23 | Traceability, security checks, handover, publication decision | Final evidence and open gates |

## Acceptance review

Read each row with the original outcome and method above. Paths are under apps/web. [Regression](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) records scope and exits. Partial means the feature exists but coverage is incomplete.

| ID | Relevant files | Result and final disposition |
|---|---|---|
|H01|src/app, tests/integration|Verified inventory and signed baseline, initial static states only |
|H02|src/app/globals.css, tests/browser/design-system.spec.ts|Partial. 153 after checks within width, picker usable, native zoom and loaded-state matrix open |
|H03|guide-picker.tsx, mock-exams.tsx, visual-workspace.tsx|Partial. Focus and Escape cases pass, exhaustive target and obscuration review outstanding |
|H04|tutor-workspace.tsx, mock-exams.tsx|Partial. Sampled tree and DOM checks pass, manual AT blocked by unavailable equipment |
|H05|globals.css, design-system.spec.ts|Partial. Both theme samples pass, remaining states require manual contrast audit |
|H06|guide-picker.tsx, tutor-workspace.tsx, tutor.spec.ts|Partial. Selection, attribution and withdrawal tested, exhaustive approach speech review open |
|H07|study-library.spec.ts, notes.spec.ts, tutor.spec.ts|Partial. Cited reading verified, magnified and spoken conflict handling outstanding |
|H08|visual-workspace.tsx, visuals.spec.ts|Partial. Step focus and data tested, math and drawing alternatives need manual review |
|H09|decks.spec.ts, exams.spec.ts|Partial. Automated coverage per regression log, manual keyboard and AT rating review outstanding |
|H10|mock-exams.tsx, mock-exams.spec.ts|Failed adjustment criterion. Accommodation not implemented. Separate design review authorized only. Timer and submit tests do not close this |
|H11|tutor.spec.ts, globals.css|Partial. Synthetic speech invalidation passes, physical speech and motion checks blocked |
|H12|apps/api tests, tests/integration|Automated scope per regression report. No change to authorization or scoring. Live evidence remains open |
|H13|tests/integration/learner.ts, Playwright configs|Chromium family verified. Other engines and physical checks blocked by unavailable environments |
|H14|tests/browser, tests/integration|Partial. Samples and suite evidence below. Comprehensive performance formally assigned to 5I |
|H15|docs/phase-5h and Phase 5 tracker|Engineering review recorded. No publication approval or release closure implied |

Component paths are relative to src/components/workspace. Signed spec names are relative to tests/integration. See [owner checks](12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md) for remaining verification and [findings](16_ACCESSIBILITY_FINDINGS_AND_REMEDIATION_REGISTER.md) for learner impact.

## Conditional closeout disposition

The [bounded regression run](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) updates H07, H09, H12 and H14. No clean full signed run. H15 documentation completed for review only.

| Open gate | Evidence still required |
|---|---|
| H10 timing | Adjustment criterion failed. [Separate proposal](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) needs owner approval, implementation and tests. Current 5–90 unchanged. |
| H04 manual screen readers | Actual announcement order, errors, dialogs and focus with desktop and mobile AT. Browser tree evidence is partial. |
| H02/H03/H11 physical devices | Touch, orientation, software keyboard, zoom, motion and voice on actual equipment. |
| H13 independent engines | Firefox and WebKit unavailable in this setup. Chrome and Edge share Chromium. |
| Comprehensive WCAG review | All states including remaining character surfaces, contrast, input alternatives and independent DV09 decision. No conformance claim. |
| 5I performance | Matched percentiles, INP, retained memory, layout and earlier regressions. No acceptance by sample. |

Use the [manual protocol](12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md). Timing and product corrections stay explicit prerequisites, not automatic 5I deferrals.

## Final 5H review · PR 50 baseline

This is an engineering sample against [WCAG 2.2](https://www.w3.org/TR/WCAG22/). Completed means the specified local check ran, not that every criterion or user journey conforms. Earlier rows remain a dated baseline. The following disposition supersedes their browser availability and G.4–7 assumptions.

| IDs | Local result | Remaining acceptance |
|---|---|---|
| H01 | Completed. 15 page modules and 18 browser variants including dynamic practice | Anonymous and active owner states sampled. Recovery links and all combinations of account state require manual review |
| H02 | Completed geometry sweep, partial reflow acceptance. 432 observations in [03](03_RESPONSIVE_LAYOUT_AND_REFLOW_REMEDIATION.md) | Software keyboard, long sources and broader interactive zoom |
| H03 | Partial. Keyboard search, Escape, trigger focus and disclosure dismissal verified | Target spacing, full focus order, obscuration on real devices |
| H04 | Partial. Native controls and reset description, conflict status, browser trees | Screen-reader announcements and form recovery |
| H05 | Partial. Token checks and redundant text labels | Visual contrast across every state and actual high-contrast systems |
| H06 | Completed keyboard previews for all seven and filtered-choice guard | T12 physical and AT review incomplete. Artwork admission blocked by rights |
| H07–09 | Partial. Signed material, note, visual, card and plan tests plus [narration](11_REDUCED_MOTION_AND_NARRATION_ACCESSIBILITY.md) | Document meaning, math and nonvisual board equivalence need human review |
| H10 | Outstanding. Existing range does not satisfy adjustment option | [Policy and implementation](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) blocked on explicit approval and subsequent tests |
| H11 | Partial. Synthetic sources and real muted Edge events | Physical audio, permission and AT coexistence |
| H12 | Local API, gateway and owner checks in [15](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) | Live provider, independent security and privacy gates open |
| H13 | Independent Firefox and WebKit settings paths completed, cross-device acceptance partial | Real mobile and AT lab evidence blocked by equipment |
| H14 | Bounded sample only | Comprehensive performance deferred to 5I, no budget waiver |

### A and AA review boundaries

* Perceivable. 1.1.1, 1.3.1–5 and 1.4.1–5, 1.4.10–13 need review of actual content order, orientation, field purpose, zoom, spacing, alternatives and transient UI. No new time-based video introduced. Do not assume blanket exemptions for 1.2.1–5 if media scope changes.
* Operable. Review 2.1.1, 2.1.2, 2.1.4, 2.2.1–2, 2.3.1, 2.4.1–7 and 2.4.11, 2.5.1–4 and 2.5.7–8. Test aim targets against the [24 CSS pixel rule and exceptions](https://www.w3.org/TR/WCAG22/#target-size-minimum). A contained diagram must still expose text and keyboard controls. No assumption of an essential timer.
* Understandable. Check language changes, predictability, consistent help, errors and prevention, redundant entry and authentication (3.1.1–2, 3.2.1–4 and 3.2.6, 3.3.1–4 and 3.3.7–8). Test password managers and recovery with the real provider separately.
* Robust. 4.1.2 and 4.1.3 need platform AT verification of actual names, roles, values and status announcements, including withdrawal and asynchronous completion. DOM checks cannot certify the spoken output.

Comprehensive WCAG acceptance remains outstanding. Preserve [DV01–DV14](../DEFERRED_VERIFICATION_REGISTER.md).
