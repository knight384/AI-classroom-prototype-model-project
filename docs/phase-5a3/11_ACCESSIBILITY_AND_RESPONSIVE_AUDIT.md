# 11 · Accessibility and responsive findings

Use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [project criteria](../PHASE_5_ACCEPTANCE_CRITERIA.md). This is a partial audit. IDs correspond to the backlog.

## Automated browser evidence

Signed Chromium run, exit 0. All 126 observations had zero document overflow at default text size. Mobile dashboard Menu activated by focus and Enter, opened a native dialog and restored trigger focus on Escape. This checks one return path only. At 320, raw dimensions below 24 in one direction include 11 exam controls and 5 lesson controls. Inspect associated labels, spacing and inline exceptions before assigning 2.5.8 failures. Aim for 44px effective targets.

Second run exit 0, reduced motion and 320×640. First Tab after repeated navigation reached Skip to content on dashboard, visuals, exams and classroom, with computed 2px solid crimson outline. After setting root font size to 200%, scroll widths respectively 392, 522, 410 and 392px (F01). This stress probe combines enlarged text and narrow display. It does not isolate native browser zoom or establish a standalone 1.4.10 failure. Check header flex sizing, min-content and wrapping before assuming a cause. Keep two-dimensional panning inside the diagram only.

## Static and visual review

- F02 · globals.css uses `.field { border: 1px solid var(--border)` with card background. sRGB relative luminance gives light #dce1e9 against white 1.31:1 and dark #3a465b against #1d2432 1.63:1. Where this is the only boundary, target 3:1 under 1.4.11. Proposed boundary pairs give 4.22 and 5.28. Existing primary text pairs give 6.47 and 8.26. Recheck rendered disabled, hover and high-contrast variants.
- F03 · exam-goals.tsx lines 131–140 disable Priority topics and Save goal without explaining the prerequisite at the action. Provide visible guidance tied to the topic group. In auth-form.tsx Feedback provides role alert/status. Add field-specific association for known errors, retain generic credential errors. Verify 3.3.1, 3.3.2 and 4.1.3 with assistive technology.
- F04 · visuals-320-light shows the text component list and equation alongside a decorative SVG. Verify equivalents for every scene and step, including changed connections. Provide a board jump. Role labels survive portrait removal. Retain push-to-start audio, cancellation and explicit unavailable messaging.
- Review keyboard order through account disclosure, assessment controls and destructive confirmations. Test visible focus against every surface, sticky obstruction, dialog initial focus, trapping and restoration, radio names, live announcements and no duplicate reads.

Physical keyboard and touch devices, screen readers, browser zoom, landscape, software keyboards, forced colors, magnifiers, voice hardware and independent review remain open. No automated conformance score or full AA sign-off.
