# Study performance on Windows

## Method

Production builds on the same Windows host, local signed fixtures and Playwright Chromium. One browser worker. Desktop 1440×900 and phone 390×844 at 4× CPU slowdown, scale 1, no network shaping. Plan of 20 fresh contexts per route per profile per build with the same empty account shape and default reviewed visual. After cold load, visit the dashboard with no lessons and activate the corresponding workspace link. Open the phone menu before timing. Endpoints are the visible upload input plus empty state, note source selector, conversation title input or whiteboard. DOM click to observed visibility includes locator overhead. These measures sample navigation readiness.

Nearest-rank median / p75 / p95 / worst in ms except unitless layout shift and gzip bytes. LCP and shift are early observations through readiness plus 350 ms. Shift sums exclude recent input. Script bytes count unique initial JS responses compressed individually on trial one. Raw measurements and scratch harnesses remain local in work/d-close and work/e-review, signedProfileE.jsonl and web/tests/integration/eprofile.spec.ts. Baseline overlapped some backend and compiler activity. The host clock jumped between sessions. No causal attribution is possible.

| Build | Profile | Route | Pairs | LCP | Load end | Warm | Early shift | gzip B |
|---|---|---|---|---|---|---|---|---|
| Before | Desktop | study | 20 | 108 / 144 / 188 / 248 | 137 / 192.9 / 269.2 / 304.3 | 64.4 / 75.5 / 90.8 / 116.4 | 0 / 0 / 0 / 0 | 154917 |
| Before | Desktop | notes | 20 | 104 / 148 / 188 / 208 | 142.1 / 205.1 / 255.6 / 262.4 | 202.8 / 220.5 / 232.3 / 235.3 | 0 / 0 / 0 / 0 | 155188 |
| Before | Desktop | tutor | 20 | 104 / 132 / 152 / 164 | 134.4 / 181.1 / 227.3 / 235.4 | 106.4 / 113.8 / 125.1 / 214.7 | 0 / 0 / 0 / 0 | 156734 |
| Before | Desktop | visuals | 20 | 112 / 144 / 156 / 212 | 144.4 / 180 / 222.5 / 289.7 | 109.9 / 120.2 / 245.4 / 263.1 | 0.0126 / 0.0126 / 0.0126 / 0.0126 | 158660 |
| Before | Phone | study | 20 | 476 / 588 / 832 / 852 | 1201.1 / 1409.2 / 1622.2 / 1751.1 | 385.6 / 449.9 / 475.8 / 496.5 | 0 / 0 / 0.0048 / 0.0061 | 154917 |
| Before | Phone | notes | 20 | 460 / 508 / 588 / 712 | 1098 / 1233.1 / 1359.5 / 1383.1 | 388.3 / 514.7 / 563.8 / 592.6 | 0 / 0.0029 / 0.0029 / 0.0061 | 155188 |
| Before | Phone | tutor | 20 | 540 / 624 / 684 / 684 | 1169.7 / 1401.7 / 1543.8 / 1588.2 | 357.7 / 398.9 / 442.7 / 1234.2 | 0 / 0.0029 / 0.0048 / 0.0061 | 156734 |
| Before | Phone | visuals | 20 | 456 / 596 / 628 / 684 | 1108.2 / 1219.5 / 1359.1 / 1437.9 | 415.4 / 448.3 / 513.7 / 549.6 | 0.0266 / 0.0266 / 0.0328 / 0.0328 | 158660 |
| After | Desktop | study | 20 | 468 / 640 / 696 / 760 | 947.9 / 1309.4 / 1573.9 / 2073.7 | 584.8 / 771.7 / 1589.6 / 1659 | 0 / 0 / 0 / 0 | 155741 |
| After | Desktop | notes | 20 | 3288 / 3572 / 3772 / 3800 | 928.8 / 1080.5 / 1213.8 / 1287.7 | 1855.6 / 2042.7 / 2478.2 / 3378 | 0 / 0 / 0 / 0 | 155839 |
| After | Desktop | tutor | 20 | 2956 / 3396 / 3876 / 5240 | 997.5 / 1281.3 / 1368.1 / 1700.7 | 1155.9 / 1357.2 / 1462.1 / 1483.2 | 0 / 0 / 0 / 0 | 157466 |
| After | Desktop | visuals | 20 | 484 / 560 / 672 / 1032 | 947.3 / 1052.9 / 1554.4 / 2002.9 | 1501 / 2016.6 / 3626.7 / 3712.1 | 0.0018 / 0.0018 / 0.0018 / 0.0018 | 158989 |
| After | Phone | study | 20 | 588 / 676 / 1228 / 1316 | 1603.9 / 1873 / 3850.7 / 4120.9 | 1328.7 / 1469.7 / 2167.3 / 2231.6 | 0 / 0 / 0 / 0.0048 | 155741 |
| After | Phone | notes | 20 | 3508 / 4284 / 4488 / 5324 | 1396.3 / 2043.2 / 2512.3 / 2569.4 | 2147.4 / 2624.2 / 4138.6 / 4148.2 | 0 / 0 / 0 / 0 | 155839 |
| After | Phone | tutor | 20 | 2828 / 3540 / 5052 / 5460 | 1318.9 / 1691.3 / 3188.8 / 4221.1 | 1430.4 / 1518.1 / 2850.9 / 3281.1 | 0 / 0 / 0 / 0 | 157466 |
| After | Phone | visuals | 20 | 3344 / 3868 / 4312 / 5708 | 1324.2 / 1591.5 / 2034.5 / 2362.7 | 2171.6 / 3090 / 4450 / 4771.6 | 0.0047 / 0.0047 / 0.0047 / 0.0047 | 158989 |

## Page switching

A signed two-page synthetic PDF used two warm-up switches then 20 alternating real page requests per profile. Timings run from click through visible target text and the next animation frame. Click Event Timing includes warm-up and only surfaced events ≥16 ms. Post-GC Runtime.getHeapUsage follows 500 ms settling before and after ten switches. Raw files are signedReadBase.jsonl and signedReadFinal.jsonl. Both reader probes exited 0.

| Build | Profile | Ready page ms | Observed click ms | Events | Heap delta B |
|---|---|---|---|---|---|
| Before | Desktop | 72 / 73.2 / 75 / 123.6 | 32 / 40 / 40 / 40 | 22 | 197548 |
| Before | Phone | 147.2 / 160.1 / 179.1 / 189.8 | 56 / 56 / 80 / 80 | 22 | 194936 |
| After | Desktop | 502.1 / 988.7 / 1340.1 / 1373.6 | 64 / 96 / 176 / 184 | 22 | 310888 |
| After | Phone | 753.2 / 1009 / 1240.5 / 1277.7 | 88 / 120 / 200 / 344 | 22 | 312392 |

## Acceptance

Keep the [original budgets](../phase-5a4/13_FRONTEND_PERFORMANCE_BUDGETS.md). LCP 2,500 ms, load 1,000 ms, warm 500 ms, growth 15 KiB, CLS 0.10, ready fetch 750 ms, interaction 200 ms and heap growth 10 MiB. No private page cache was added, so cached switching ≤200 ms is unverified. Keyboard timing, full journey CLS, full INP, heap object retention and zero retained revoked previews remain open. Dialog clearing and 404s are functional evidence only. No physical-device inference.

Performance acceptance is blocked. Desktop and mobile ready-page timings exceed budget. Repeat on a stable host with matched controls before drawing conclusions about rendering or service cost.

## Run disposition and bounded investigation

The baseline probe completed 160 cold/warm pairs, exit 0. The updated probe exceeded the 1,800,000 ms benchmark deadline after 127 pairs, exit 1. The continuation used only missing mobile indices, exit 0 in 420.294 seconds. All 160 distinct pairs appear above. Preserve signedRemaining.jsonl alongside the original data. No completed trial was replaced.

- Every route missed both load and warm targets. Notes and tutor missed LCP in both profiles. The board missed LCP on the phone. No early shift exceeded 0.10.
- Script growth was 824 bytes for study, 651 for notes, 732 for tutor and 329 for visuals. Both observed click p75 values and both heap deltas met their numeric limits.
- Reader controller time changed from 23.526 to 114.727 seconds. The notes and tutor panels appear after authenticated lists resolve. Late content is a profiling candidate, but the observer did not identify LCP elements. Neither server latency nor rendering nor host load has been isolated as the cause. Do not hide evidence or cache private pages based on these runs.
- Alternate builds on a stable host with matched power and background workload. Trace request and hydration timings and capture LCP elements. Keep missed thresholds open for owner disposition and 5I.

## Bounded follow-up on 9382b9e and the uncommitted 5E build

Recalculation from both sets of 160 unique route/profile/index records reproduced the p75s above. Use those distributions for acceptance. Even the redesigned desktop study median of 584.8 ms exceeded its former worst of 116.4 ms. Mobile notes already missed warm navigation at baseline, and all four mobile load p75s already exceeded 1 s. No threshold changed.

The small diagnostic used the two saved production builds sequentially on Windows. The old source matched the Git archive and the new source matched the working tree. Each had one cold/warm pair per route at each original viewport and CPU setting. The signed empty learner, default scene, browser and loopback setup were unchanged. The scratch runner logged only timing metadata for provider fetches. Local diagnostic records are work/d-close and work/e-review signedDiag.jsonl and signedDiag1.server. Values below are single observations in ms, never replacement percentiles.

| Route | Desktop warm old → 5E | Phone warm old → 5E | Phone LCP old → 5E | 5E phone last essential response end from activation |
|---|---:|---:|---:|---:|
| Study | 1632 → 2598 | 903 → 3781 | 716 → 596 | 3250 |
| Notes | 3826 → 4727 | 2126 → 4108 | 688 → 5028 | 3551 |
| Tutor | 1885 → 2720 | 1413 → 1449 | 392 → 4236 | 876 |
| Visuals | 1158 → 1086 | 1977 → 4617 | 604 → 4112 | 3892 |

### Confirmed waits

- All eight baseline warm observations also exceeded 500 ms during this run. At the gateway, each protected request verifies claims and reads the session before forwarding. Across the full probes, server-side API fetches to response headers had medians of 555 and 848 ms respectively (71 each, including setup and dashboard). Five synthetic auth fetches per run had medians of 5 and 25 ms. These timings exclude local token processing and cannot characterize live Supabase.
- The redesigned phone notes route started its five list requests at 508–521 ms. The slowest ended at 3,551 ms. The tutor started two at 753–759 ms. These are parallel reads after route activation. The visible forms await their respective list groups. Library readiness depends on one document list. Resource names also include Next route fetches. A repeated route name alone does not prove a duplicate business request.
- The phone board requested its reviewed scene at 974 ms, finishing at 3,892 ms. Four management reads overlapped it even with options closed. They are independent of scene rendering. Their contribution to latency is unquantified. Postponing them would change availability of saved items and pending work on first expansion.
- The old phone LCP candidates were introductory text or a heading. On 5E the notes paragraph painted at 5,028 ms after list completion at 4,411 ms, the tutor heading at 4,236 ms after completion at 3,969 ms and the visual heading at 4,112 ms after the scene at 3,966 ms. Content arriving later can change which element is largest. Moving only static copy would leave readiness waits intact.

### Limits on attribution

The one-second host samples showed aggregate CPU median/peak 20/66% before and 21/85% on 5E, with minimum free RAM 2,149 and 1,933 MiB. This cannot rule out single-core pressure, paging, power changes or earlier contention. No suspended network request was observed in these 16 route samples. The previous suspended preview remains separate evidence.

Cold browser long tasks reached 1,214 ms before and 1,036 ms after on the throttled phone. Delays before first data requests include route startup, hydration and scheduling. No component-level profiler established expensive derived state or duplicate renders. The first DOM mutation sometimes preceded the source response and could reflect retained route elements, so those timestamps were rejected. Last essential response to locator observation on the phone spans about 531–725 ms, combining browser work, framework scheduling and test polling. Do not subtract it from results or label it all Playwright overhead.

No production optimization was justified in this pass. The evidence identifies latency on required reads and later LCP candidates but does not isolate a removable critical-path operation. Preserve authenticated reads, parallelism and withdrawal checks. At 5I correlate server spans, route-specific DOM commits, paint and locator completion under stable conditions. Compare the board with management activation isolated before considering any scheduling change.

### Reader diagnostic and closeout

The combined scratch probes exited 1 after writing all route observations because the PDF helper was missing. A separate corrected probe used the original two-page PDF fixture on 5E, exit 0. Local signedPageProbe.jsonl records the initial fetch and four alternating switches per device. The table excludes the initial fetch. Resource duration is a browser request interval. The other two times start at click. A mutation observer looked for the expected new text. DOM arrival is not proof of paint.

| Profile | Switch | Fetch ms | Text in DOM ms | Locator plus next frame ms | Gap ms |
|---|---:|---:|---:|---:|---:|
| Desktop | 1 | 669.5 | 691 | 937.1 | 246.1 |
| Desktop | 2 | 468.6 | 521 | 700 | 179 |
| Desktop | 3 | 296.3 | 308.5 | 514.7 | 206.2 |
| Desktop | 4 | 838.8 | 948.5 | 1341 | 392.5 |
| Phone | 1 | 1345.5 | 1378.3 | 1751.6 | 373.3 |
| Phone | 2 | 55.4 | 338.4 | 453.5 | 115.1 |
| Phone | 3 | 50.7 | 231.6 | 574.9 | 343.3 |
| Phone | 4 | 426.2 | 449.1 | 571.4 | 122.3 |

The gap includes Playwright polling, browser scheduling and frame alignment. It shows real observation overhead but cannot be subtracted from the original distribution. A slow request can itself exceed 750 ms. Preserve all original misses. Functional closeout is conditional, with [5I verification required](../PHASE_5_ACCEPTANCE_CRITERIA.md#phase-5e-conditional-handover-to-5i). No app changes or new qualifying benchmark matrix.
