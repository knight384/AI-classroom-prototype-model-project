# 05 Study Workspace Performance Remediation

## Study workspace

[Earlier 5E findings](../phase-5e/11_FRONTEND_PERFORMANCE_REPORT.md) used empty accounts. Do not subtract these values from historical samples. Populated desktop warm p75 was 209.6 ms library, 333.6 notes, 223.4 tutor and 245.2 whiteboard. Mobile was 485.1, 447.8, 422.7 and **504.1** respectively. Mobile library load missed at 1,212 ms. Mobile notes, tutor and whiteboard LCP were 2,112, 460 and 1,960 ms.

On the 15th ranked mobile whiteboard trial, five management and content requests started between +317 and +328 ms and took 80–112 ms each. The matching element appeared around +436 ms. Notes also requests five independent resources. These requests overlap. Their sum is not a serial delay. The study library sample started the list at +292 ms and completed it 37 ms later. Browser scheduling, route processing, hydration and rendering are possible contributors to the remaining interval. No isolated evidence supports skipping ownership checks or preloading documents.

The ready-page measurement activates Preview on an already listed two-page synthetic PDF and ends on visible first-page text. Desktop 83.9/146.2/527.3/1182.7 ms and phone 204.3/286.2/450.2/492.1. Both p75 values pass. Real page changes reauthorize against the gateway. No cache was introduced to meet a separate 200 ms cached-page budget. Source handoff and withdrawal are covered by the signed cases. Cross-source citation preview retention remains incompletely characterized.

The second correction releases the closed delete dialog's reference to its prior trigger, clears the pending name and invalidates the deleted page bookmark. A queued close cannot clear a reopened confirmation. See 08 for verification. No changes to retrieval, revisions or annotation scope.

## Alternating study comparison

Original versus final build, one ready PDF and no lessons per equivalent learner. 80 observations, exit 0, signedStudyPair.jsonl. Same paired protocol as 06, ending on the named preview button then opening the first page. CLS observation stops before the preview action.

Median / p75 / p95 / maximum, nearest rank. Milliseconds except bytes and unitless CLS. D desktop, M constrained mobile. Gap is locator observation minus the frame probe and never subtracted. Script gzip is sampled on round zero.

| Profile | Route | Pairs | Load | LCP | Warm | Gap | JS B | CLS |
|---|---|---:|---|---|---|---|---:|---|
| D | baseline | 20 | 282.6/326/734.5/778.3 | 196/224/512/556 | 130.3/236.4/342.0/397.4 | 35.5/93.9/116.5/129.9 | 158229 | 0/0/0.0018/0.0018 |
| D | candidate | 20 | 272.5/295.6/1097.5/1220 | 196/216/616/852 | 133.7/223.9/338.6/522.4 | 34.3/53.2/107.0/129.4 | 158267 | 0/0/0.0018/0.0018 |
| M | baseline | 20 | 1413.3/1652.5/2560.3/3517.5 | 560/684/1000/1612 | 529.0/670.7/1209.2/1731.1 | 82.0/116.5/499.8/525.8 | 158229 | 0/0/0.0029/0.0072 |
| M | candidate | 20 | 1057.2/1175.3/1400.4/1505.3 | 444/556/924/964 | 412.6/575.2/1202.2/2219.6 | 80.3/100.1/417.4/498.7 | 158267 | 0/0/0/0.0029 |

Page activation to visible text (median/p75/p95/max ms) was 106.1/145.3/235.9/310.3 before and 103/146.6/295.5/368.3 after on desktop. Phone 296.1/426.3/502.9/543.6 before and 275.2/350.1/478/718.1 after. The 750 ms gate passes locally.

Phone load and warm p75 still fail. In the ranked candidate warm sample the document request began +379 ms and took 37 ms. The frame text signal occurred at +490 ms versus observed readiness +575 ms. No subtraction. Gzip growth was 38 B. The cleanup changes deletion lifetime, not initial requests. Host variance prevents assigning the lower timings to that fix.

## Final bounded mobile evidence

Historical warm study 575.2 and visuals 504.1 ms. Paired reference → candidate 310.0 → 331.5 and 359.4 → 359.8 ms respectively. Study load previously 1,175.3, paired 648.5 → 691.5. Ready page 200.7 → 179.9. First observed study API/RSC start p75 1,058.9 ms on cold candidate. Recorded requests followed load. No evidence for speculative loading or weakening source checks. Report 13 retains the full distributions. No mobile changes or general speedup claim.
