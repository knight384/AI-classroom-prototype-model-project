# 14 Frontend Performance And Resource Verification

One paired production sample, signed synthetic learner, fresh Chromium pages at 390×844. Sum gzip sizes of unique script responses by route readiness. Measure Enter to visible Tavi radio from the Playwright process. Both probes passed with exit 0.

| Route | Initial JS bytes before → after | Change | Picker ms before → after |
|---|---:|---:|---:|
| Classroom |154415 → 154508|+93|84 → 84|
| Tutor |159006 → 159179|+173|109 → 87|

Both deltas below 15 KiB in this sample. Focused signed pending UI 50 ms and six mode selections 267 ms. No additional writes on presentation changes. No inferred speedup or percentile acceptance. No new fetches, animation loops or growing collections. Timer uses existing clock updates and discrete status strings. Layout shift, retained heap, interaction latency, loaded exam and board routes still require controlled measurement. Preserve earlier misses.

## Final 5H review · PR 50 baseline

Replayed the [5G.7 production probe](../phase-5g7/13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) at 390×844, 60 ms latency and 200000/100000 bytes/s with the same empty portrait manifest. One final signedProbe run passed, exit 0. Observations include test-runner scheduling.

| Metric | 5G.7 corrected | Final 5H |
|---|---:|---:|
| Gzip B to catalog / through lesson |156551 / 165771|156891 / 166111|
| Catalog readiness ms |363.9|396.4|
| Picker to Apply ms |132|196|
| Initial / save / reload request ms |82.4 / 97.9 / 79.9|81 / 104 / 77.6|
| Non-input shift sum through lesson / saved reload |0 / 0.02099|0.01421 / 0.02099|
| Post-GC heap increase B |229508|240396|

Each route grew 340 B relative to the final G.7 sample. Single requests for initial read, explicit save and reload. Header stayed at 72 px. Simulated start dispatch 0.5/0.3/0.4 ms and stop 0.3/0.2/0.1 ms. No active fake handle at end. No acoustic claim. The picker and catalog took longer in this sample. Neither causality nor percentile acceptance follows from this pair. Preserve 15 KiB growth, 0.10 CLS, 500 ms navigation, 2500 ms LCP, 750 ms ready-page retrieval, INP and long-session budgets.

Across three cycles of tutor, visuals, classroom and dashboard with account open and Escape, preference requests after the initial read were zero. Post-GC document count remained one. DOM node counts were 1031 → 1007 → 1006 → 1036. Listener counts were 385 → 393 → 393 → 393. JS heap bytes were 4,765,252 → 5,559,672 → 5,749,436 → 5,947,672. The +1,182,420 B trend warrants long-session measurement and attribution in 5I. Neither a leak nor memory acceptance is established.
