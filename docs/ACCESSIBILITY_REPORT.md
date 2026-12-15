# Accessibility assessment

Phase 3 Chromium evidence includes keyboard sign-in, mobile drawer restoration, answer selection, submission dialogs, keyboard card reveal, whiteboard alternatives, reduced motion and 390-pixel reflow. Six CSS foreground/background pairs measured 6.47–15.69 to one. [Evidence](PHASE_3M_REPORT.md)

The accessibility reviewer should repeat sign-in, lesson recovery, source preview, timed submission and revision at 200% zoom and 320 CSS pixels, in each theme. With NVDA verify heading order, status announcements, remaining-time warnings, focus after errors and dialogs, mathematical speech and equivalent chart data. Test keyboard-only cancellation and text fallback. Record browser, OS, assistive technology version, route, barrier and retest evidence. Accommodation policy, manual review and conformance acceptance remain open.

## Post-merge narrow viewport regression

Windows, Chromium 159.0.8154.6 through Playwright, local synthetic authentication. The single keyboard case passed in 13.5 s. The expanded three-case run passed in 18.8 s (exit 0, no failures or skips). It checks keyboard sign-in, a single main landmark, dashboard H1, named drawer and current link, Tab inside the dialog, Escape focus return and 320 CSS pixel reflow with reduced motion requested. It also checks at least 4.5 to 1 for foreground/background, muted/card, primary foreground/primary and AI text/surface in light and dark login-page styles. These are eight computed token pairs. They cannot establish every rendered contrast, focus sequence, motion alternative or screen-reader announcement. Keep manual zoom, Windows NVDA, timed accommodations and independent accessibility review open.
