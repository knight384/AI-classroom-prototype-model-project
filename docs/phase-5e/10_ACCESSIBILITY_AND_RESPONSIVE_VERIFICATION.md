# Accessibility and responsive verification

The [capture inventory](SCREENSHOT_MANIFEST.md) covers desktop, tablet and mobile with light and dark samples. The signed tests exercised real keyboard actions on preview, return, pagination, disclosure, saved board, pan and conflict recovery. Semantic headings, region labels, focus outlines, associated file errors and live status messages remain available. The file control uses explicit required semantics and displays validation errors on submit.

| Finding | Evidence and limits |
|---|---|
| F04 | Board-first default, keyboard jump, graph table and reduced motion verified. At 320×800 with 125% root text the graph fits without document overflow. At 390px the keyboard pan moves the board while window offsets stay unchanged. Slider-free zoom and reset remain available. |
| F07 | Draft survives explicit conversation creation. Citation preview closes on Escape with trigger focus restored. A full page link remains available. |
| F11 | Named evidence and revision recovery improved. Post-withdrawal edits survive. Broader memory navigation remains for 5F. |
| F03 | Unchanged, assigned to 5F. |

These targeted checks do not establish independent WCAG compliance. Full keyboard journeys, assistive technology, 200% text across all states, physical touch and voice devices still need review.
