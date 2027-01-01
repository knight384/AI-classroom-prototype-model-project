# 03 Responsive Layout And Reflow Remediation

Measured before and after using production Next.js, Playwright Chromium and local signed fixtures. Each of 17 variants ran at 320×640, 375×740, 390×844, 768×1024, 1024×768, 1440×900, 844×390, 320×640 at 200% root size and 390×844 with 1.5 line height, 2em paragraph margin, .12em letter and .16em word spacing. Two animation frames after each change, 153/153 observations per build had one main, one h1, no page-width excess and no sampled headings or controls past the right edge. This samples structure, not every nested clip or loaded state.

globals.css now uses one scrolling guide surface also on narrow screens. Enlarged controls and actions share the scroll path. Compare before/dialog.png with after/dialog.png under the local evidence root. The doubled-text keyboard test exercises pagination at 320×640 and 844×390. Browser zoom, physical keyboards and software keyboards need separate checks.

Supplemental headless system Chrome used disposable profiles with default browser zoom set before launch. Login at 200% reported devicePixelRatio 2, inner/scroll width 631/631. At 400% the corresponding values were 4 and 315/315. Both tests passed, exit 0. This verifies login zoom only. Repeat on interactive authenticated workflows.

## Final 5H review · PR 50 baseline

Measured the landing page, four auth modes, account, dashboard, catalog, history, memory, library, notes, visuals, flashcards, goals, timed mock entry, tutor and a signed active lesson. Each ran in light and dark at 320×640, 375×740, 390×844, 768×1024, 1024×768, 1440×900, 1920×1080, 640×450, 320×225 and 844×390. Additional cases used 320×640 at double root size and 390×844 with the spacing override above. The 432 observations each had one main and one H1, no page width excess and no sampled right-edge overflow of the selected controls, links and H1/H2. This checks geometry, not every private content length or clipping condition.

Chrome with isolated native default zoom profiles, outer width 1280, signed dashboard and open guide dialog. At 100%, 200% and 400% the measured pixel ratios were 1, 2 and 4. Inner and document widths matched at 1262, 631 and 315 CSS px respectively. Escape returned focus. The broad sweep preceded the final WebKit event correction. No layout styles changed afterward. These are browser observations, not physical-device certification.

The first headless zoom PNGs captured only part of the enlarged viewport. Retain them as diagnostic artifacts. A final native Chrome probe at 200% and 400% used full compositor captures. It verified dialog width, searched for Tavi, selected by keyboard, checked Apply and Save within the viewport, saved the guide and restored focus via Escape. Settings scroll vertically at high zoom. Keep status discoverability and AT reading order open.
