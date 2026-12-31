# Performance and resource verification

Synthetic learner, local Next production builds, Chromium 390 × 844, 60 ms latency and 200000/100000 bytes/s down/up. Same catalog and lesson steps as [5G.5](../phase-5g5/13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md). One diagnostic per build, three opt-in utterances with Nera, Tavi and Nera. Gzip sum of unique script response bodies through network idle. Comparing historical observations, not a contemporaneous matched matrix.

| Build | Catalog gzip B | Through lesson gzip B | Portrait bodies B | Picker ms | Non-input shift sum |
|---|---:|---:|---:|---:|---:|
| 5G.5 empty |150569|160609|0|309|0.01515|
| 5G.6 empty |154407|163627|0|281|0.000289|
| 5G.5 geometric |154979|165019|912|268|0.01093|
| 5G.6 geometric |158274|167494|912|351|0.000289|

Empty growth +3838 and +3018 B within 15 KiB for these samples. Geometric growth +3295 and +2475 B. Non-input shifts below 0.10. Neither sample proves full-route or p75 acceptance.

| Sample | Empty | Geometric |
|---|---|---|
| Click to synthetic speak call, ms | 0.8, 0.6, 0.2 | 0.5, 0.2, 0.3 |
| Click to synthetic cancel call, ms | 0.4, 0.2, 0.1 | 0.3, 0.2, 0.2 |
| Synthetic start to explaining image insertion, ms | No images | 87.3, 88.6, 105.7 |
| Main thread TaskDuration across sequence, ms | 545.2 | 636.8 |
| Idle TaskDuration over one second, ms | 6.23 | 5.55 |
| Post-GC total JS used B, before → after | 5259992 → 5563540 | 5392444 → 5784720 |
| Active fake handles after stop | 0 | 0 |

Measured local browser dispatch and DOM insertion after decode. No physical start, acoustic cancellation, amplitude, device CPU, native-memory or leak certification. Total heap growth +303548 and +392276 B includes other application work. The image did not return after synthetic withdrawal. Logs signedEmpty6.log and signedGeom6.log and the probe definition probe.txt remain in the isolated g6 evidence directory. Keep long-session memory, INP, cold and warm matched samples, physical tests and unresolved 5D, 5E, 5F and 5G.5 budgets for 5I.

The final signed run observed source withdrawal 437 ms after the DELETE response for active narration and 67 ms for queued narration. These include Playwright observation of preview removal and cancellation. They are neither acoustic cutoff nor pure event-handler timings. Earlier signedAll samples were 61 and 56 ms. Retain this variation for 5I.
