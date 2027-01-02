# 23 Performance And Resource Verification

## Local measurements

Nearest-rank percentiles in ms for the [fixed workload](21_BOUNDED_WORKLOAD_VERIFICATION.md). Same interpreter, local synthetic ASGI clients, SQLite and no paid calls. Each revision used its own session bootstrap. Percentiles are descriptive only. For fewer than 20 samples report median and observed maximum rather than infer a tail.

| Operation | n per revision | 163f015 p50 / p75 / p95 | Candidate p50 / p75 / p95 |
|---|---:|---:|---:|
| Deck list |24|21.881 / 23.204 / 33.634|21.294 / 22.096 / 25.647|
| Document poll |24|21.700 / 23.609 / 26.044|20.881 / 23.484 / 26.669|
| Exam timing |24|16.085 / 16.862 / 19.443|16.103 / 16.923 / 19.023|

| Short series | n | Baseline median / max | Candidate median / max |
|---|---:|---:|---:|
| Excess polls |8|24.422 / 28.464 allowed|3.756 / 4.062 denied|
| Four simultaneous peers |16|77.116 / 155.824|68.006 / 110.787|
| Transactional upload |8|70.048 / 108.922|75.488 / 84.026|
| Replay |8|44.106 / 49.100|38.563 / 43.886|

Recovery took 31.31 ms once. Median admission including HTTP and DB increased 5.44 ms on uploads. This does not isolate the SQL statement or establish causation. With Python allocation tracing enabled, 504 scoped reservations measured 93.3 / 103.2 / 141.6 microseconds. Expiring 24 entries and taking one permit over 21 runs measured 359.1 / 390.0 / 404.8 microseconds.

After the API workload, 66 window entries and zero active permits remained. The final cleanup lane retained one key with zero outstanding permits. Traced current / peak bytes went from 1,608 / 4,632 to 18,408 / 21,520 including the growing timing arrays. This is not process RSS or proof of absence of leaks. No new durable counter rows or tables. Reuse existing job storage.

Gzip sum across .next/static JavaScript files 274,237 → 275,290 bytes (+1,053). Same isolated lockfile setup. This total cannot certify any route's transfer. Keep the 15 KiB per-route growth budget, navigation p75 500 ms, LCP 2,500 ms, CLS 0.10, page retrieval 750 ms and all Phase 5 memory, INP and device obligations. The full backend overlapped the benchmark. No production performance acceptance.

## Bounded PDF lifecycle investigation

One pair of existing fixtures per configuration. Base uses the archived 163f015 API, candidate uses the working API without an injected guard, limited adds the synthetic opt-in policy. All runs use the same candidate production web build, signed loopback fixture, fresh SQLite and worker per run, 150 ms worker poll setting and retained 15 s parser deadline. This isolates the API factor, not a full historical frontend comparison. The disposable probe copied the original scenarios and added observation only. No sleeps, retries, assertion edits or changes to the deployed code. A Windows host with variable scheduling is not a controlled performance lab.

Times in ms from the browser request event (0) using same-host wall timestamps. Browser and API markers include scheduling and clock granularity. Temporary observer records DOM text presence, not a paint or a successful Playwright assertion. The child writes a marker on module entry before heavy imports. File writes add overhead. SQL times include application work and commit. Document and job flush or insertion markers are not durable until the same transaction commits. No job reservation exists separately from the job row.

| API / PDF | API received | authorized | upload slot | accept starts | capacity start | capacity end | row flushed | job staged | commit | slot released | HTTP 202 | claim | original loaded | spawn | child entry | parse start | parse end | reaped | terminal committed | list polls | terminal read | list 200 | page 200 | DOM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| base invalid | 38 | 64 | 67 | 71 | — | — | 131 | 132 | 164 | 166 | 178 | 220 | 305 | 314 | 609 | 2026 | 2148 | 2315 | 2339 | 1266,2419 | 2596 | 2602 | — | 2628 |
| base valid | 229 | 282 | 290 | 399 | — | — | 582 | 586 | 729 | 729 | 769 | 897 | 1204 | 1208 | 2113 | 4135 | 4522 | 4897 | 5012 | 1834,3028,4208,5486 | 5717 | 5731 | 6322 | 6430 |
| candidate invalid | 160 | 525 | 527 | 529 | 672 | 674 | 690 | 692 | 719 | 720 | 748 | 1102 | 1316 | 1319 | 1722 | 3240 | 3378 | 3659 | 3770 | 1975,3121,4291 | 4486 | 4498 | — | 4507 |
| candidate valid | 259 | 403 | 403 | 405 | 643 | 646 | 716 | 733 | 885 | 887 | 925 | 971 | 1214 | 1222 | 1757 | 3597 | 3683 | 3775 | 3887 | 1946,3099,4260 | 4471 | 4545 | 5015 | 5030 |
| limited invalid | 168 | 284 | 286 | 288 | 404 | 411 | 425 | 428 | 453 | 453 | 481 | 568 | 854 | 859 | 2073 | 4804 | 4935 | 5125 | 5219 | 1617,2912,4118,5300 | 5596 | 5610 | — | 5625 |
| limited valid | 20 | 224 | 224 | 236 | 323 | 359 | 377 | 379 | 401 | 401 | 524 | 685 | 740 | 746 | 1377 | 2675 | 3048 | 3267 | 3364 | 1462,2581,3743 | 3880 | 3903 | 4250 | 4462 |

For valid documents publish returns after the transaction has released the lease. Failed jobs settle through finish. The parser subprocess is already reaped at that point. Baseline has no study capacity hook. Candidate default invokes a no-op hook. Limited performs the database count. Early list responses report processing.

| API / PDF | Accept transaction | Queue | Claim to spawn | Launch | Child to parse | Parse | Return and reap | Finalize | Commit to DOM | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base invalid | 93 | 56 | 94 | 295 | 1417 | 122 | 167 | 24 | 289 | 2628 |
| base valid | 330 | 168 | 311 | 905 | 2022 | 387 | 375 | 115 | 1418 | 6430 |
| candidate invalid | 190 | 383 | 217 | 403 | 1518 | 138 | 281 | 111 | 737 | 4507 |
| candidate valid | 480 | 86 | 251 | 535 | 1840 | 86 | 92 | 112 | 1143 | 5030 |
| limited invalid | 165 | 115 | 291 | 1214 | 2731 | 131 | 190 | 94 | 406 | 5625 |
| limited valid | 165 | 284 | 61 | 631 | 1298 | 373 | 219 | 97 | 1098 | 4462 |

The two baseline and default valid cases missed the five-second text assertion, as did the limited invalid case. The process launch plus pre-parse spans were 2,927, 2,375 and 3,945 ms respectively. Parsing itself took 387, 86 and 131 ms. The default valid case committed at 3,887 ms and the DOM observer saw text at 5,030 ms. The limited invalid case was not terminal until 5,219 ms. The baseline valid case committed at 5,012 ms. Polling and first-page retrieval add real latency beyond commit. A successful later DOM observation cannot override an assertion timeout.

The limited capacity checks measured 7 and 36 ms including instrumentation. No 429 during PDF work. No evidence that SQL capacity dominated these samples. No clean attribution of a performance delta to that check from six sequential observations. Pre-parse includes interpreter initialization, module imports, setup, scheduling and input. It does not isolate CPU, disk or memory pressure. There was no direct host counter series. No evidence of a parser timeout, lease expiry, second attempt or stale publication. Default age windows remained zero. The earlier busy-sweep fix is unchanged. The historical jobs lack these internal markers, so do not retroactively assign the measured breakdown to them.

## Final subprocess profile · bounded matched study

One sequential pass in the order base, candidate, limited. Fresh local API copies, databases, browser contexts and worker per configuration. The fixed production web build is the candidate in every case. Base is the archived 163f015 backend. Candidate uses normal defaults. Limited uses the disposable four-second upload policy. Identical PDF bytes, child interpreter, working tree layout, 15 s communicate timeout, resource restrictions and five-second UI assertions. No external traffic, policy changes, security setting changes, persistent parser or parallel test load during the comparison. No independent clean hosted machine was available. Cold cache, power state and scheduler placement were not controlled. A single pair per configuration is not sufficient for comparative percentiles or causal ranking.

The temporary probe wraps Popen, records the child's module entry, module load boundaries and process CPU, and times FileLoader.get_data calls. Child timings are buffered until exit, outside the protocol on stdout. The worker retains its original shields, probes and fences. Process launch includes pipe allocation. Entry after Popen includes interpreter startup, site, module dispatch and instrumentation overhead. Import intervals include transitive code and some file waits. The original time markers are not a kernel-level scheduler trace.

### Launch, import and parser detail in milliseconds

| Case | Popen | Return to module | Stdlib | pypdf wall | pypdf CPU | Office import | Config | Reader init | PDF total | Exit to reap | Process total | Child CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base bad | 26.0 | 451.6 | 94.6 | 576.8 | 406.2 | 28.8 | 0.0 | 35.2 | 35.2 | 65.4 | 1280.4 | 734.4 |
| base good | 52.7 | 427.7 | 280.5 | 1315.5 | 625.0 | 56.8 | 0.0 | 74.9 | 80.5 | 84.2 | 2314.1 | 1031.2 |
| candidate bad | 19.6 | 80.7 | 46.8 | 221.6 | 203.1 | 15.8 | 0.0 | 16.4 | 16.4 | 23.7 | 424.7 | 312.5 |
| candidate good | 7.7 | 82.3 | 39.3 | 224.7 | 203.1 | 9.7 | 0.0 | 21.6 | 25.6 | 56.7 | 446.0 | 312.5 |
| limited bad | 81.6 | 411.4 | 253.9 | 1165.1 | 640.6 | 37.6 | 0.0 | 109.6 | 109.6 | 75.5 | 2140.9 | 1015.6 |
| limited good | 22.0 | 574.6 | 264.9 | 1252.0 | 718.8 | 52.6 | 0.0 | 74.8 | 87.0 | 285.9 | 2539.0 | 1062.5 |

Reader init is nested in PDF total. For invalid input the reader raises, so its value runs to the exception boundary. Configuration was below observed wall-clock resolution. Process CPU is sampled at the exit marker and excludes subsequent teardown. Variation in unaccounted wall time is compatible with descheduling, I/O waits or loader costs, without identifying a specific cause.

| Case | File reads | Combined ms | Max ms | Host busy % | Available MiB before | After |
|---|---:|---:|---:|---:|---:|---:|
| base bad | 143 | 150.9 | 18.6 | 18.7 | 3248 | 3283 |
| base good | 143 | 309.6 | 38.6 | 20.6 | 3204 | 3187 |
| candidate bad | 143 | 41.5 | 1.7 | 36.4 | 3523 | 3522 |
| candidate good | 143 | 41.4 | 1.7 | 32.0 | 3512 | 3555 |
| limited bad | 143 | 277.6 | 41.3 | 19.4 | 3879 | 3900 |
| limited good | 143 | 242.7 | 29.4 | 20.3 | 4056 | 4053 |

File-loader spans overlap imports and include Python overhead. They exclude other filesystem calls, native loading and interpreter startup. Host busy is the GetSystemTimes aggregate over the subprocess lifetime, not a per-core queue. GlobalMemoryStatusEx measured available physical memory. The slower cases did not uniformly have less free memory or higher aggregate CPU. No evidence identifies an antivirus contribution, no settings were changed and no scheduling or disk saturation conclusion follows.

### End-to-end milestones from upload initiation in ms

| Case | Admitted | Slot | Row | Commit | Ack | Claim | Processing | Spawn | Reap | Settlement | Terminal read | Page 200 | DOM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base bad | 227 | 235 | 402 | 521 | 535 | 557 | 814 | 841 | 2124 | 2146 | 2685 | — | 2707 |
| base good | 256 | 258 | 300 | 322 | 377 | 600 | 786 | 789 | 3104 | 3186 | 3754 | 3966 | 3971 |
| candidate bad | 24 | 24 | 48 | 63 | 70 | 155 | 196 | 197 | 622 | 652 | 1105 | — | 1120 |
| candidate good | 12 | 12 | 36 | 45 | 53 | 134 | 160 | 161 | 607 | 635 | 1100 | 1153 | 1158 |
| limited bad | 224 | 224 | 603 | 627 | 662 | 944 | 1113 | 1116 | 3262 | 3287 | 4041 | — | 4056 |
| limited good | 107 | 107 | 215 | 248 | 271 | 413 | 580 | 580 | 3121 | 3344 | 3610 | 3714 | 3725 |

All six five-second UI assertions passed. The interval from request observation to DOM is distinct from the assertion clock. Polling observes committed state after a further delay. No extra claim, timeout or queue starvation was observed. No evidence isolates a cost caused by 6D admission. The instrumented data cannot recover missing historical subprocess events.

### Independent subprocess controls

Three fixed rounds sequentially on the same Windows host without the application services. Reversed order in round two. Same virtual environment, parent working directory in archived API, minimal child environment, piped input and 15 s limit. No-op includes creation and shutdown. Imports use CPython -X importtime on classroom.study_extract. Invalid and valid calls use the real uninstrumented extraction module. Invalid exit 2 is expected with no publication, valid exit 0 produced both ordered pages. Micro harness exit 0. Times in ms.

| Round | Action | Popen | Wall | Child exit |
|---|---|---:|---:|---:|
| 1 | noop | 103.95 | 549.97 | 0 |
| 1 | imports | 22.95 | 1794.43 | 0 |
| 1 | bad | 11.92 | 734.99 | 2 |
| 1 | good | 14.59 | 759.26 | 0 |
| 2 | good | 12.37 | 1409.52 | 0 |
| 2 | bad | 12.98 | 1192.5 | 2 |
| 2 | imports | 70.75 | 1040.35 | 0 |
| 2 | noop | 15.57 | 457.6 | 0 |
| 3 | noop | 139.39 | 639.1 | 0 |
| 3 | imports | 16.49 | 976.21 | 0 |
| 3 | bad | 12.84 | 2473.96 | 2 |
| 3 | good | 20.34 | 1509.34 | 0 |

| Round | site | Extraction module | pypdf | Provider imports | Generic | Codecs |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 270.02 | 1264.32 | 952.37 | 593.54 | 192.13 | 127.96 |
| 2 | 60.63 | 669.99 | 537.3 | 235.99 | 102.17 | 32.89 |
| 3 | 62.52 | 591.79 | 463.35 | 208.21 | 91.74 | 30.44 |

Cumulative import spans are nested, order-sensitive and instrumented. Provider imports are local PDF library dependencies, not external services. Their measured duration is not permission to remove them. The same parser modules and unchanged fixture bytes varied without API pressure. The dominant measured pre-parse interval was importing pypdf in all six signed probes. That does not establish why an earlier job exceeded its deadline. Neither a parser behavior change nor a new cross-document process lifetime was justified.

## Final verification disposition

The final default signed suite passed 38/38 in 244.583 s with zero skips and exit 0. The separate focused backend run passed 48/49 with zero skips and exit 1. PostgreSQL competing-process claim and restart verification timed out. Phase 6D remains conditionally reviewable only. This section supersedes earlier publication recommendations. Prior runs and decisions below remain historical evidence.

The focused worker timeout occurred in a distinct claim process. No paired child timing exists for that failure. Do not extrapolate the measured PDF import spans to the claim test. See the [run ledger](22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) and [security matrix](20_SECURITY_REGRESSION_AND_ABUSE_TEST_MATRIX.md).
