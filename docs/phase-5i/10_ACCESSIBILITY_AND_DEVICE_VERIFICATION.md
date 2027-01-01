# 10 Accessibility And Device Verification

**Local automation passed for the exam correction. T12, DV09 and full accessibility acceptance remain open.** All runs used synthetic users. They preceded the study deletion cleanup. Consult 12 for its signed regression.

| Check | Result | Exit |
|---|---|---:|
| Chromium signed supplemental | 5 passed including focus, contrast observations, guide modes, FSRS and timer milestones | 0 |
| Headless installed Chrome, native profile zoom | 3 passed at 100%, 200%, 400%. Measured viewport and scroll widths agreed at 1262, 631 and 315 CSS px for dashboard picker, Escape restored focus | 0 |
| WebKit | 2 signed exam cases passed | 0 |
| Firefox | 2 sandbox launch failures with Windows InstallerPrefs error, 2 host passes | 1 then 0 |
| Edge | 2 sandbox launch failures with crashpad pipe error, 2 host passes | 1 then 0 |

The two focused cases exercise adjusted timing with 200% root text and changed clock, plus delayed history and failed policy during resume. This does not establish full browser parity. No user profile or physical device audit. 36 samples in two themes, 1,408 measurable direct text elements, no below-threshold suspects among sampled flat backgrounds. 22 small target observations across both themes require individual spacing, label or exception review. Layered backgrounds, disabled states, all focus indicators and actual spoken output are not certified.

The forced-colors picker exercise checked Tab containment and cancellation. The accelerated five-minute browser clock exercised five-minute, one-minute and thirty-second status transitions while server time remained authoritative. No per-second live countdown was introduced. Full real-time announcements on physical devices remain outstanding.

Follow the [manual protocol](../phase-5h/10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY.md). Retest with NVDA, VoiceOver and TalkBack, pointer and touch, native zoom, high contrast, reduced motion, actual device audio, long sessions, offline resume, cancellation and withdrawal. Confirm that the study dialog releases the name and restores focus after Escape and successful deletion. Record failures for independent review.
