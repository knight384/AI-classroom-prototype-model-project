# 03 Responsive Layout And Reflow Remediation

Measured before and after using production Next.js, Playwright Chromium and local signed fixtures. Each of 17 variants ran at 320×640, 375×740, 390×844, 768×1024, 1024×768, 1440×900, 844×390, 320×640 at 200% root size and 390×844 with 1.5 line height, 2em paragraph margin, .12em letter and .16em word spacing. Two animation frames after each change, 153/153 observations per build had one main, one h1, no page-width excess and no sampled headings or controls past the right edge. This samples structure, not every nested clip or loaded state.

globals.css now uses one scrolling guide surface also on narrow screens. Enlarged controls and actions share the scroll path. Compare before/dialog.png with after/dialog.png under the local evidence root. The doubled-text keyboard test exercises pagination at 320×640 and 844×390. Browser zoom, physical keyboards and software keyboards need separate checks.

Supplemental headless system Chrome used disposable profiles with default browser zoom set before launch. Login at 200% reported devicePixelRatio 2, inner/scroll width 631/631. At 400% the corresponding values were 4 and 315/315. Both tests passed, exit 0. This verifies login zoom only. Repeat on interactive authenticated workflows.
