# 13 Final Performance Acceptance Matrix

## Decision · performance acceptance withheld

### Populated reference build

All 400 unique route, profile and index cells completed. Six failed or interrupted observations remain recorded separately in 04. The original mock row predates remediation. See [06](06_FLASHCARD_AND_EXAMINATION_PERFORMANCE.md) for the alternating mock comparison. Do not substitute its empty dashboard for this populated journey. See 05 for the later deletion correction.

Median / p75 / p95 / maximum, nearest rank. Milliseconds except bytes and unitless CLS. D desktop, M constrained mobile. Gap is locator observation minus the frame probe and never subtracted. Script gzip is sampled on round zero.

| Profile | Route | Pairs | Load | LCP | Warm | Gap | JS B | CLS |
|---|---|---:|---|---|---|---|---:|---|
| D | practice | 20 | 235.9/445.2/921.6/1094.7 | 164/308/560/596 | 138.2/322.5/498.8/1086.4 | 56.9/101.4/118.1/527.6 | 166110 | 0.0015/0.0015/0.0158/0.0158 |
| D | results | 20 | 238/496.9/1196.6/1424.5 | 160/380/800/816 | 118.8/501.3/1084.2/1598.4 | 41.2/110.5/456.8/497.5 | 166110 | 0/0/0.0158/0.0158 |
| D | catalog | 20 | 249.2/539.8/1267.5/1507 | 168/384/932/1172 | 88.1/110.4/420.2/616.5 | 81.8/104.4/410.9/613.9 | 156890 | 0/0/0.0158/0.0158 |
| D | study | 20 | 252/371.9/1012/1067.6 | 176/276/720/808 | 109.7/209.6/968.1/1091.7 | 48.6/63.7/363.4/523.6 | 158229 | 0/0/0.0159/0.0159 |
| D | notes | 20 | 253.1/378.8/1157.7/1232.9 | 592/876/2556/2884 | 223.8/333.6/1797.3/3112.2 | 71.6/101.3/450.6/567.8 | 158353 | 0/0/0.0158/0.0158 |
| D | tutor | 20 | 257.8/383/1262.5/1436.7 | 544/1108/2608/2780 | 112.3/223.4/992.5/1090.4 | 38.6/89.3/285.2/347.7 | 159522 | 0/0/0.0158/0.0159 |
| D | visuals | 20 | 239.3/382/1093.8/1742.3 | 156/272/736/1148 | 224.7/245.2/985/1702.9 | 91.5/102.8/421/449.3 | 159773 | 0.0018/0.0018/0.0176/0.0176 |
| D | cards | 20 | 255.5/437.8/705.7/933.5 | 168/300/472/704 | 228.3/327.0/1535.3/1758.3 | 80.3/88.3/458.8/578.3 | 163852 | 0.0899/0.0899/0.1256/0.1275 |
| D | goals | 20 | 262.3/504.7/996.6/1404.2 | 196/364/816/1108 | 219.2/267.7/1091.1/1170.2 | 66.3/102.7/386.0/508.3 | 159162 | 0/0/0.0158/0.016 |
| D | mock | 20 | 255.9/456.2/1003.1/1279.6 | 176/332/792/816 | 218.8/258.5/1067.7/1141.4 | 67.1/104.5/483.4/556.1 | 158953 | 0.1313/0.1313/0.2421/0.2581 |
| M | practice | 20 | 668.2/1012.3/1153.9/1193.4 | 1604/2204/2752/2832 | 310.8/423.2/1121.7/1127.9 | 91.8/126.7/513.7/540.8 | 166110 | 0.0128/0.0128/0.0218/0.0218 |
| M | results | 20 | 774.1/875.7/1712.5/1767.2 | 1496/2032/3640/3904 | 288.2/353.5/1071.5/1226.5 | 83.4/106.3/282.0/513.5 | 166110 | 0/0/0.0218/0.0218 |
| M | catalog | 20 | 707.7/1144.7/1333.9/1535.1 | 276/476/604/624 | 274.6/508.4/730.4/936.9 | 236.9/471.4/706.7/911.7 | 156890 | 0/0/0.0218/0.0218 |
| M | study | 20 | 690.9/1212/1723.8/1737.5 | 328/444/824/1260 | 277.4/485.1/1076.6/1103.8 | 101.8/106.7/509.3/527.3 | 158229 | 0.0218/0.0218/0.066/0.066 |
| M | notes | 20 | 608.2/884.8/1215/1531.9 | 1388/2112/2668/2688 | 302.1/447.8/1588.8/1898.7 | 74.9/89.6/456.3/540.9 | 158353 | 0/0.0218/0.0218/0.0218 |
| M | tutor | 20 | 692.8/983.2/1079.7/1270.2 | 296/460/648/764 | 292.9/422.7/1092.1/1252.1 | 97.7/124.3/385.6/510.9 | 159522 | 0/0.0218/0.0218/0.066 |
| M | visuals | 20 | 612.2/877.7/1142.3/1469.5 | 1192/1960/2648/3120 | 306.2/504.1/1092.2/1125.5 | 68.4/97.8/380.7/394.4 | 159773 | 0.0047/0.0218/0.0218/0.0266 |
| M | cards | 20 | 799.3/1018.9/1503/1695.3 | 404/556/768/932 | 349.1/487.6/1144.1/1212.4 | 106.0/132.9/368.1/391.1 | 163852 | 0.0396/0.0563/0.066/0.066 |
| M | goals | 20 | 887.8/1170.6/1705.4/1745.7 | 568/724/868/876 | 368.4/773.0/1152.6/1889.0 | 87.5/108.9/495.0/500.1 | 159162 | 0.0218/0.0218/0.0218/0.066 |
| M | mock | 20 | 727.7/1057.7/1421.3/1564 | 344/488/660/772 | 373/637.8/1125.5/1900.9 | 72.1/118.4/506.6/572.0 | 158953 | 0.2927/0.2927/0.5567/0.5567 |

### Independent dispositions

| Gate | Local result | Disposition |
|---|---|---|
| Warm p75 ≤500 ms | Dashboard to desktop results 501.3. Phone catalog 508.4, visuals 504.1, goals 773.0, original mock 637.8. Phone return from practice 619.9 and results 528.9 | Failed. Corrected mock passes in its own matched comparison only |
| Cold LCP p75 ≤2500 ms | All populated cells within budget, highest 2204 | Local observed pass only |
| Loopback load p75 ≤1000 ms | Phone practice 1012.3, catalog 1144.7, study 1212, cards 1018.9, goals 1170.6, original mock 1057.7 | Failed. Retain the corrected mock result in its own cohort |
| Initial JS growth ≤15 KiB/route | Mock +0 B. Other unchanged routes have absolute values only | Partial. No full release-to-release comparison |
| CLS ≤0.10 | Four desktop card journeys exceeded 0.10 (max 0.1275) and original mock failed. Corrected mock peak 0.0062 | Failed. Full sessions and card attribution outstanding |
| Local interaction p75 ≤200 ms | Sampled keyboard and pointer below threshold. Long mobile outliers | Sample only. Full INP unverified |
| Ready page p75 ≤750 ms | 146.2 desktop and 286.2 phone | Local pass |
| Cached switch p75 ≤200 ms | No authorized cached path measured | Unverified |
| Heap ≤10 MiB after ten switches | Baseline +308480 B after GC | Local pass, see 08 |
| Zero retained revoked previews | Deleted text absent in sampled heap and DOM, server 404 | Incomplete across interruption, account and citation paths |
| Portrait 60 KiB, 512², 2 MiB/speaker, 8 MiB total | Empty pack | Blocked on authorized art |
| p95 frame ≤20 ms, zero attributable ≥50 ms tasks, zero idle redraw | No production motion pack or attributable trace | Unverified |
| Extra React commit p95 ≤4 ms and no transcript remount | No matched profiling builds | Unverified |
| DV10 capacity, saturation, cost and real devices | Host loopback only | Outstanding |

### Timing details

Local event groups by interaction ID (count then median/p75/p95/max ms) at the 16 ms floor. Key events desktop 157 groups 16/16/32/80 and phone 315 groups 48/72/112/392. Pointer/click events desktop 150 groups 16/16/40/80 and phone 693 groups 64/112/216/624. A keyboard activation can also emit a click. These groups can overlap. Metrics cover initial and navigation interactions until the second observed frame, not all session events. The stored first-page retrieval metric is separate.

Free memory at sample start ranged from 2.12 to 5.00 decimal GB. Whole-host CPU busy deltas were 31.2/36.9/53.5/97.9 percent. Not process-level attribution. Do not discard slow samples. On the rank-15 mobile goals journey 649 ms passed before the goals request, which took 49 ms. A second request started at +653 ms for 35 ms. The critical delay preceded both. Do not optimize the database on that basis. A card outlier combined 0.0475, 0.0400 and 0.0400 within one window. Isolate source nodes before changing card geometry.

### Follow-up

Capture server spans without learner identifiers, profiling commits, full Event Timing attribution and a clean field-equivalent run. Match populated state and timings across final artifacts. Preserve the 5D–5H backlogs, including mobile tails, withdrawal, observed heap growth and physical-device testing. Do not infer a speedup from older cross-host data.

### Later study build

The [study A/B](05_STUDY_WORKSPACE_PERFORMANCE_REMEDIATION.md) adds a confirmed 38 B growth within budget. Phone p75 load 1,175.3 and warm 575.2 both missed. Individual page retrieval passed. Corrected withdrawal journey +297,556 B after ten switches. The [mock A/B](06_FLASHCARD_AND_EXAMINATION_PERFORMANCE.md) preceded the isolated study cleanup. Unchanged surfaces were not independently reprofiled after each build. Keep all earlier findings.

## Final bounded comparison · acceptance still withheld

240 valid observations, 120 matched pairs, 20 per route, no skipped, missing or failed observations. See [protocol](03_PERFORMANCE_MEASUREMENT_METHODOLOGY.md). Warm in the two full tables means dashboard to destination. Practice and results returns to Reviewed topics are separate below.

### Before desktop CSS

Median / p75 / p95 / maximum, nearest rank. Milliseconds except bytes and unitless CLS. D desktop, M constrained mobile. Gap is locator observation minus the frame probe and never subtracted. Script gzip is sampled on round zero.

| Profile | Route | Pairs | Load | LCP | Warm | Gap | JS B | CLS |
|---|---|---:|---|---|---|---|---:|---|
| D | cards | 20 | 104.6/160.3/175.3/184.9 | 76/116/132/140 | 98.1/105.6/211.7/225.9 | 38.5/52.5/121.4/124.1 | 163851 | 0.0899/0.0899/0.0899/0.0899 |
| M | practice | 20 | 430.8/776.4/1052.4/1118.9 | 908/1880/2372/2380 | 168.3/360.6/403.4/445.2 | 40.5/92.8/115.9/139.8 | 166109 | 0.0128/0.0128/0.0128/0.0128 |
| M | results | 20 | 448.6/878.4/1159.9/1297.8 | 1004/2124/2468/2680 | 239.9/351.6/396.5/420.5 | 73.0/94.2/101.7/102.9 | 166109 | 0/0/0/0.0085 |
| M | study | 20 | 435.5/648.5/1058.2/1214.5 | 224/312/468/528 | 166.9/310.0/388.6/506.0 | 39.6/69.1/92.4/106.6 | 158267 | 0/0.0218/0.0218/0.0218 |
| M | goals | 20 | 498.2/892.7/1246.5/1336.9 | 280/472/724/732 | 228.3/356.9/524.6/536.5 | 67.7/94.4/106.2/110.3 | 159161 | 0/0.0218/0.0218/0.0218 |
| M | visuals | 20 | 419.3/828.1/980.1/1077 | 848/1708/2188/2200 | 261.7/359.4/451.1/463.2 | 90.9/102.8/105.3/105.9 | 159772 | 0.0047/0.0218/0.0266/0.0266 |

### Final candidate

Median / p75 / p95 / maximum, nearest rank. Milliseconds except bytes and unitless CLS. D desktop, M constrained mobile. Gap is locator observation minus the frame probe and never subtracted. Script gzip is sampled on round zero.

| Profile | Route | Pairs | Load | LCP | Warm | Gap | JS B | CLS |
|---|---|---:|---|---|---|---|---:|---|
| D | cards | 20 | 113/166.7/177.4/185.2 | 84/124/136/140 | 99.6/106/214.9/216.3 | 25.3/38.7/94.3/106.7 | 163853 | 0/0/0.0139/0.0139 |
| M | practice | 20 | 477.2/943.8/1118.5/1886.7 | 1056/2140/2480/3432 | 184.1/344.6/387.9/388.3 | 49.9/89.2/105.3/109.9 | 166111 | 0.0128/0.0128/0.0128/0.0158 |
| M | results | 20 | 420.1/787.7/1049.6/1079.7 | 976/1788/2476/2616 | 179.9/312.3/424.3/465.6 | 36.0/89.6/113.4/119.1 | 166111 | 0/0/0/0 |
| M | study | 20 | 463.5/691.5/1110.8/1257.7 | 248/336/524/572 | 178.9/331.5/394.9/474.4 | 47.8/62.0/99.2/111.7 | 158269 | 0/0.0048/0.0218/0.0218 |
| M | goals | 20 | 513.2/1101.5/1229.8/1852.3 | 284/580/712/956 | 187.5/330.1/361.4/459.9 | 40.9/59.7/111.1/114.6 | 159163 | 0/0.0218/0.0218/0.0218 |
| M | visuals | 20 | 418.2/927.4/1111.6/1452.2 | 860/1900/2336/2720 | 252.8/359.8/442.3/952.2 | 71.4/104.7/122.7/379.9 | 159774 | 0.0047/0.0218/0.0266/0.0266 |

### Selected navigation and resource timing

Median / p75 / p95 / maximum in ms. Classroom rows measure the return to catalog. Others use the dashboard journey. Each row has 20 observations with a completed API or RSC resource starting in the click window. First is click to first such request. Span includes gaps through last response. Tail ends at observed visibility. Long sums whole durations of long tasks starting during the window. Percentiles do not add. No component attribution or subtraction from acceptance.

| Build | Route | Observed | First | Span | Tail | Long |
|---|---|---|---|---|---|---|
| baseline | cards | 98.1/105.6/211.7/225.9 | 0.9/1.0/1.7/1.7 | 62.7/84.9/110.3/163.1 | 35.3/48.5/109.9/112.2 | 0/0/0/0 |
| candidate | cards | 99.6/106/214.9/216.3 | 1.0/1.5/1.6/1.6 | 81.8/90.6/119.2/145 | 29.6/33.7/81.4/96.7 | 0/0/0/0 |
| baseline | practice | 325.1/549.3/691.2/715.0 | 189.1/388.1/508.2/551.9 | 13.7/18.3/22.1/24.7 | 129.6/142.3/158.2/183.7 | 61/163/243/264 |
| candidate | practice | 337.3/526.8/728.2/755.9 | 195.9/417.8/545.2/577.8 | 14.8/16.4/24.8/26.3 | 126.5/140.8/161.9/167.3 | 62/195/244/246 |
| baseline | results | 342.3/586.4/714.5/738.5 | 198.8/424.1/551.5/573.7 | 14.8/17.4/21.1/24.2 | 132.1/143.4/154.9/166.6 | 66/207/256/310 |
| candidate | results | 327.7/496.4/681.9/739.5 | 183.6/352.7/561.8/569.0 | 14.3/17.4/39.0/40.7 | 123.6/133.6/147.9/159.3 | 63/157/242/258 |
| baseline | goals | 228.3/356.9/524.6/536.5 | 14.3/22.7/39.0/40.1 | 117.1/236.9/347.4/379.2 | 97.3/118.3/132.8/150.1 | 0/0/66/73 |
| candidate | goals | 187.5/330.1/361.4/459.9 | 14.4/20.7/28.2/40.5 | 109.7/214.5/253.7/258.3 | 78.4/115.1/141.9/161.1 | 0/0/0/0 |
| baseline | study | 166.9/310.0/388.6/506.0 | 13.1/24.5/41.0/41.3 | 96.2/151.1/251.7/352.5 | 59.5/103.9/134.5/135.4 | 0/0/0/54 |
| candidate | study | 178.9/331.5/394.9/474.4 | 14.5/24.1/43.1/47.1 | 96.2/173.0/267.1/300.9 | 70.5/89.8/126.7/137.6 | 0/0/0/54 |
| baseline | visuals | 261.7/359.4/451.1/463.2 | 13.7/24.9/32.2/35.1 | 141.7/233.1/313.3/332.2 | 109.4/118.6/135.8/157.5 | 0/0/0/0 |
| candidate | visuals | 252.8/359.8/442.3/952.2 | 15.3/23.5/41.7/44.2 | 140.1/218.6/303.1/535.3 | 103.0/113.6/144.0/391.3 | 0/0/0/59 |

Study ready-page times before and after were 132.1/200.7/315.2/323.3 and 126.2/179.9/304.7/341.7 ms. Both p75s meet 750 ms. All six LCP p75s meet 2,500 ms and navigation sample CLS maxima meet 0.10. Sampled script gzip increased 2 bytes per route against 15 KiB allowed. This covers these builds only.

**Failed on this candidate** — mobile practice to catalog 526.8 ms against 500 and mobile goals load 1,101.5 ms against 1,000. The 496.4 ms results return has little margin. Prior failures and untested surfaces stay open. Keep generation-time shifts in 06 separate. Full INP, hardware, motion attribution, profiling and long-session acceptance remain outstanding.

Candidate cold mobile observations had no recorded API or RSC request starting before loadEventEnd in 100 trials. Whole durations of long tasks starting before load had p75 567/464/447/456/498 ms for practice/results/goals/study/visuals. These durations can cross load. Goals load p75 was 1,222.1 then 513.2 across blocks. Every mobile route was faster on load in the second block. This does not identify a root cause. Retain both blocks. Do not infer a mobile speedup from a desktop CSS change.
