# Motion and workstation performance

Windows Chromium, Next production build on loopback, 1440 by 900. Twenty new contexts per build with synthetic session. Measure dashboard loadEventEnd, observed LCP, click to classroom heading and enabled topic action (alternating keyboard and pointer), and sum of layout shifts without recent input through that transition. Nearest rank, milliseconds except shift.

| Build | Measure | p50 | p75 | p95 | Maximum |
|---|---|---|---|---|---|
| baseline | load | 230.4000 | 248.6000 | 279.1000 | 280.6000 |
| baseline | lcp | 180.0000 | 204.0000 | 220.0000 | 224.0000 |
| baseline | warm | 92.0000 | 105.1000 | 123.9000 | 126.1000 |
| baseline | shift | 0.0177 | 0.0177 | 0.0177 | 0.0177 |
| timings | load | 180.9000 | 206.9000 | 257.1000 | 710.8000 |
| timings | lcp | 144.0000 | 156.0000 | 204.0000 | 624.0000 |
| timings | warm | 94.3000 | 103.5000 | 152.2000 | 152.3000 |
| timings | shift | 0.0142 | 0.0142 | 0.0158 | 0.0158 |

Dashboard initial script URLs individually gzipped once per build grew from 184143 to 184848 bytes, within 15 KiB here. No other route bundle claim. The first combined measurement timed out at 90 seconds after eleven samples under concurrent test load. Separate run passed in 36.5 seconds. Host load varied. No attribution of timing differences to CSS. Interaction-to-paint, field CLS, constrained devices and portrait budgets remain unverified. Keep DV10 open. Short color feedback and bounded skeleton animation respect reduced motion.
