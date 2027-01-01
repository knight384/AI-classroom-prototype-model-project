# 06 Visual Contrast And Design Consistency

The light and dark design-system checks for input edges, focus and paper passed. Existing tokens retained. Review against [WCAG 2.2](https://www.w3.org/TR/WCAG22/) 1.4.3 and 1.4.11 using 4.5:1 regular text, 3:1 large text and required non-text indicators. No color-only timer cue was introduced. Complete populated-state sampling including disabled, selected, error, forced colors and diagram labels remains open. No sitewide contrast certification.

## Final 5H review · PR 50 baseline

Supplemental signedContrast recorded 36 light/dark desktop snapshots across 18 variants, including account settings and populated practice. No skipped heading level in the sampled H1–H6 sequences. For 1,424 repeated direct text elements with measurable solid backgrounds the lowest estimated contrast was 6.28:1. No threshold flags. This uses computed RGB relative luminance, excludes disabled elements and does not certify placeholders, graphics, gradients, every focus state or every combination of themes and private content.

Three signedSpacing observations per route (320, 390 and 1440) sampled 961 control rectangles including repetitions. Used the associated label where larger. Of 52 rectangles below 24 CSS px on either axis, 26 raised potential spacing collisions. All were the unfocused skip link near the mobile menu. SignedSkip verified no center hit on the hidden link and a focused target of 130×44, 134×44 and 141×44 respectively. Enter focused main. Rectangle screening is not a complete hit-map or exception audit. Inspect inline text, labels and actual touch behavior manually. Forced-colors keyboard traversal also checked that focus did not reach background controls during the guide dialog.
