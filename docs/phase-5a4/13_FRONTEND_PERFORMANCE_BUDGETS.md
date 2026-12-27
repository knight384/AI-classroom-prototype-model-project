# 13 · Development budgets

Proposed engineering thresholds for comparable synthetic runs only. [Earlier measurements](../phase-5a3/12_FRONTEND_PERFORMANCE_AND_MOTION_STRATEGY.md) include 92–211ms loadEventEnd across four routes and early shift sums up to 0.0316. Those observations cannot establish LCP, field CLS, INP or production capacity.

| Measurement | Proposed gate |
|---|---|
| Cold page | p75 LCP ≤2.5s and loadEventEnd ≤1s on loopback with fixed data |
| Warm route | p75 activation to useful heading and enabled action ≤500ms. A pending receipt counts only for a truly asynchronous operation |
| JS | Initial compressed JS growth ≤15 KiB per route against matched baseline. No advanced renderer on initial route |
| Portrait | ≤60 KiB transfer per visible asset, ≤512×512 decoded pixels, ≤2 MiB decoded per active speaker, ≤8 MiB total active portrait cache |
| Motion | At 60Hz p95 frame interval ≤20ms during transition. No attributable main-thread task ≥50ms. Idle redraws zero |
| Render overhead | p95 extra React commit duration ≤4ms versus text mode. No full transcript remount on speaker switch |
| Stability | Full measured journey CLS ≤0.10. No focus or action displaced by portrait load |
| Input | p75 observed interaction-to-paint ≤200ms. Record keyboard and pointer separately |
| Study | p75 cached page switch ≤200ms, ready page fetch to readable text ≤750ms locally. No speculative full-document preload |
| Memory | After ten page switches retained JS heap growth ≤10 MiB after settling versus warm baseline. Zero retained revoked previews |

Use identical host, production build settings, browser build, fonts, seeded accounts and fixture sizes. Record network profile and device scale. Measure at least 20 cold and 20 warm trials per critical path before and after, save medians, p75, p95 and worst samples. Use browser performance entries, transfer logs, profiling builds separately for render cost and matched heap snapshots. Run a constrained phone separately. Missing instrumentation means unverified. Investigate outliers, disable optional enhancements first and require explicit disposition for regressions. DV10 remains open.
