# Phase 5 engineering acceptance

All checks start **unverified**. For each ID record revision, route/state, fixture, viewport, browser, theme, steps, expected and observed result, evidence link, command and exit where applicable, reviewer and disposition. Allowed outcomes are pass, fail, blocked or justified inapplicable. Record original failures alongside focused reruns. An unresolved applicable criterion prevents an unconditional pass.

| ID | Required demonstration |
|---|---|
| 5A | Reconcile the [route census](PHASE_5_DESIGN_RESEARCH_PLAN.md) to the merged tree. Every learner-facing state has a capture or documented coverage gap. Deliver journey, prioritized backlog, skill availability and reference decisions before implementation. |
| 5B | Shared components cover default, hover, focus, pressed, disabled, pending, error and success where applicable. Verify both themes, long labels, text scaling, non-color cues and consistent token use. |
| 5C | New and returning synthetic learners can resume or start via desktop and mobile. Every count and recent item reconciles to authorized API evidence. Empty data differs from failed loading. Navigation retains valid context and closes on escape. |
| 5D | Reload before and after submission, interrupt polling, double-submit and resume as the owner. Observe exactly one accepted result and unchanged scoring, feedback and retest. Verify no pre-acceptance answer key, internal prompt or cross-owner access. |
| 5E | Verify upload limits, pending, duplicate, failed and ready states. Open citations to the correct page. Edit notes with revision conflicts. Withdraw a source during generation and verify no stale publication. Check second-owner denial and keyboard access to saved diagrams. |
| 5F | Confirm deck CRUD, draft acceptance, four ratings, due times across local midnight, single review on replay and no false mastery. Validate missed tasks, practice separation, server expiry on refresh, fixed questions and deterministic topic results. |
| 5G | All four original characters have distinct text labels. Speaking follows playback and ends on cancel, failure or navigation. Reduced motion preserves meaning. Unsupported audio leaves complete text controls. Never emulate actual device verification. |
| 5H | Check 320 CSS px through desktop, tablet landscape, both themes, keyboard-only, screen reader and touch. Require logical tab order, visible unobscured focus, dialog trap and restoration, labeled errors, announced asynchronous changes and accessible equivalents for diagrams. |
| 5I | Run final visual, interaction, responsive and contract checks. Compare performance to the agreed baseline, document residual risks and hand back all deferred decisions. |

## Measurement rules

Use engineering thresholds of 4.5:1 for regular text, 3:1 for large text and essential control boundaries, and 24×24 CSS px minimum control targets or recorded spacing exceptions. Aim for 44×44 touch controls. At 200% text size and narrow widths avoid clipping, lost actions or whole-page horizontal scrolling. Contain genuinely two-dimensional content and expose equivalent text. Never auto-advance an assessment because an animation finished.

Compare like-for-like screenshots with fixed synthetic data, browser build, fonts, viewport and theme. Mask only justified nondeterminism. Review each unexpected diff before accepting a new baseline. Verify loading and motion separately. Run Chromium and assess Firefox, WebKit, Chrome and Edge availability. Record unavailable browsers or devices as blocked. Measure payload, interactions, layout shifts and memory on comparable fixtures against 5A budgets. Explain regressions and obtain explicit disposition.

## Release boundary

Retain lint, types, production build, generated contract consistency, standalone and signed browser tests, backend regression, dependency and security checks. No timeout inflation, weakened assertions or hidden skips. Attach counts and process exits. Keep API contracts, authentication, cross-owner denial, withdrawal, durable jobs and one graph worker per database invariant.

The final report must link before/after captures, coverage, remaining defects, dependency and artifact changes, release risks and a DV01–DV14 impact matrix. Return to [Phase 4](DEFERRED_VERIFICATION_REGISTER.md) without triggering any external action. Engineering completion does not authorize pilot or production.
