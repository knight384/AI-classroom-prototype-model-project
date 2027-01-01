# 06 Flashcard And Examination Performance

## Confirmed defect and correction

The initial form rendered before attempt history, topic choices and timing options. Incoming practice links moved the whole form from y=241 to 273 on desktop and from 278 to 346 on the phone. Browser shift sources also identify the displaced section, paragraph and action. The old form could briefly expose a setup that active history should suppress.

The candidate waits for the existing joined topics and history read before presenting the form or history section. A status covers the wait. Timing policy remains a separate request. Failure blocks new starts without blocking resume. No new network request, animation, cache, scoring, deadline or receipt change. The signed regression deliberately holds history and separately aborts timing metadata on reload.

## Alternating A/B against the same completed mock

`signedPair.jsonl` contains 80 successful observations across two builds and two profiles. No lost pairs. The driver exited 0. Both used an equivalent signed owner with a completed mock. Two isolated API/Next pairs ran on loopback with one worker per database. The browser alternated build and device order each round. This comparison isolates the route change. Do not pool the populated dashboard matrix with this cohort.

Median / p75 / p95 / maximum, nearest rank. Milliseconds except bytes and unitless CLS. D desktop, M constrained mobile. Gap is locator observation minus the frame probe and never subtracted. Script gzip is sampled on round zero.

| Profile | Route | Pairs | Load | LCP | Warm | Gap | JS B | CLS |
|---|---|---:|---|---|---|---|---:|---|
| D | baseline | 20 | 167.9/190.3/922/997.5 | 136/152/720/732 | 139.7/242.3/986.4/1079.4 | 49.3/105.1/451.4/550.0 | 158953 | 0.1313/0.1313/0.1313/0.1313 |
| D | candidate | 20 | 160/192.1/899.4/980.5 | 112/128/632/744 | 120.7/225.2/533.8/1103.2 | 37.6/78.4/116.8/422.1 | 158953 | 0/0/0.0019/0.0019 |
| M | baseline | 20 | 569.1/844.5/1597.8/2560.9 | 248/432/896/1088 | 312.2/572.5/1151.4/1247.2 | 95.9/116.9/329.4/573.7 | 158953 | 0.2927/0.2927/0.5567/0.5567 |
| M | candidate | 20 | 511.1/580.1/1384.8/2179.1 | 204/264/880/1168 | 281.1/344.6/1094.9/1263.1 | 91.5/112.7/410.4/521.6 | 158953 | 0/0/0.0029/0.0062 |

The corrected route meets the local navigation, load, LCP and observed CLS limits in both profiles. Baseline mobile navigation and both baseline shift distributions missed. Both initial JS totals are 158,953 B, with two opposite 2 B differences. This is a local transfer estimate. The worst corrected phone shift is 0.0062. Tail delays remain. One 1,103 ms candidate navigation included three overlapping authenticated calls lasting 518–538 ms starting 125–128 ms after activation. A separate 1,034 ms case completed those calls by about 489 ms. Neither database execution nor React alone is established as the remaining cause.

Card, goal and mock library timings appear in 13. The larger matrix uses a due card, a goal and a submitted exam. Library readiness is distinct from completing an FSRS review, rebuilding a plan or displaying a grade.

## Desktop revision centre response ordering

Held the signed revision and memory requests in turn at 1440 × 900, with one due card and one recommendation. Revision pending gave 162 → 326 → 450 px. Memory pending gave 162 → 286 → 450 px. The recommendations added 164 px and the revision totals, history and due controls added 124 px. The following section moved from y 402.8 to 690.8. Non-input shift pairs were 0.04752 + 0.04000 and 0.03856 + 0.03566. This reproduces displacement without a source disclosure or review action. Neither controlled pair alone exceeds 0.10. The four earlier excursions lack individual attribution.

Desktop CSS reserves the observed 450 px at default font size in rem, aligns content at start and reserves the 48 px totals row while pending. This is a minimum. Larger text and longer lists can expand and shorter summaries can leave space. Mobile rules, keyboard order, due calculations and controls are unchanged.

A separate pre-change draft-generation journey recorded non-input shifts 0.25985 and 0.28772 when draft controls appeared after polls. This is outside the library navigation sample. Keep the live transition risk open. No assumption that desktop summary reservation fixes draft insertion.

### Final geometry probe

On the styled candidate the revision region stayed at 450 px across both controlled response orders. The following section no longer moved on these responses. Inside the region the recommendations still moved by 100 px when revision arrived last (0.013913). The opposite order had no recorded non-input shift. See signedGeometry2.log in work/i-release and signedFinalGeometry.log in work/i-bounded. Use report 13 for unblocked measurements.

### Final paired observations

Desktop library peak CLS 0.0899 → 0.0139, zero violations in both new cohorts. The earlier four misses remain part of the record. Warm goals p75 previously 773 ms, paired 356.9 → 330.1. Goals cold load worsened from 892.7 to 1,101.5 ms and fails. No change to goals logic. Investigate startup main-thread work under controlled host conditions before considering code changes.
