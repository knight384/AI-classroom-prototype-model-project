# 04 Classroom Performance Remediation

## Classroom observations

20 cold and warm pairs on each profile for a loaded adaptive practice lesson and a completed lesson. The extra return via Reviewed topics matches the direction of the [5D finding](../phase-5d/10_PERFORMANCE_AND_VISUAL_QUALITY_REPORT.md). The main matrix instead times dashboard to target. Different fixtures, machine state and scheduling preclude a matched historical improvement claim.

| From → catalog | Desktop median/p75/p95/max ms | Phone median/p75/p95/max ms |
|---|---|---|
| Practice |146.3/168.0/1668.8/2355.0|427.2/619.9/738.4/1224.4|
| Results |155.7/302.6/1648.3/1662.2|453/528.9/608.6/777.3|

Both mobile returns exceed 500 ms, including 528.9 versus the historical 538.1. Desktop practice return passed in this cohort after the earlier 1,924.5. From dashboard, desktop results reached 501.3 and mobile catalog 508.4. Mobile practice load was 1,012.3 vs 1,000. Keep the original 1,055.4 desktop practice load and prior variations in the record.

For the ranked 15th mobile catalog observation, topics started 396 ms after activation and finished 26 ms later. Practice fetched the lesson at +232 ms for 80 ms then topics at +316 ms for 33 ms. The topic request follows the authorized snapshot, but rendering the assessment does not require that response. The dashboard also contains matching catalog text. Its early frame signal confounds observation overhead. Use the route heading and control endpoint instead. Preserve catalog prefetch, live reads and cancellation. No evidence justifies private snapshot caching or reordering the authorization path.

## Unsuccessful measurements

The first scratch setup (signedProbe) was interrupted, exit 1. The next two trials (signedDiag and signedDiag2) timed out during repeated Ohm’s law preparation, exit 1 each. The accepted second command transitioned from generating to failed with the synthetic provider. Production cause unknown. The established Ohm’s law → Electric power sequence reached awaiting_answers. signedDiag3 returned 0 but logged a mobile results click timeout. Diagnostic rows are excluded from the planned matrix.

signedMatrix recorded 138 rows, then was interrupted (exit 1). UTC start timestamps jumped from 04:18:21 to 04:55:34 on 2027-01-01. The stored practice gate expired at 04:44:34 UTC. Published quizzes past this boundary are returned expired by api_reads. Four practice checks timed out. The first resume recorded nine successes, a study timeout and an interrupted notes wait before the one-hour scratch limit (exit 1). The source of either time discontinuity is unconfirmed. No timeout changes. Subsequent blocks reused only missing cells with fresh equivalent fixtures. Blocks 12, 16, 20 reached 240, 320, 400 successes respectively, exit 0 each. Six unsuccessful matrix records remain alongside 400 usable observations.

## Final investigation of the signed classroom draft

The prior trace shows an accepted command, a queued list and a successful list 9,132 ms later. That interval measures request starts. It includes work outside the two-second timer. The worker finished by the successful response. Its exact publication time, browser visibility, event-loop delay and timeout dispatch in the original failure are unknown. The extended teardown followed the failed expectation.

In card-generation.tsx the effect reads immediately. A pending result arms one 2,000 ms timeout after the response. Effect cleanup clears the timer and aborts outstanding reads. Signal and version checks fence stale responses. A new command triggers reconciliation. The test waits for the visible draft on the original assertion clock, independent of the worker and browser clocks. A background tab could defer dispatch. No captured evidence places the failing run in the background.

The instrumented signed scenario registered visibility changes, long tasks, timeout arming and dispatch. At 569→2,573 and 3,288→5,300 ms the tab was visible. Neither interval contained a recorded long task. This establishes normal dispatch on reproduction only. No evidence justified changing worker logic, forcing another read, modifying the assertion or retrying. Keep the intermittent reconciliation risk open. For recurrence correlate job completion, response finish, visibility and timer dispatch by monotonic spans without retaining learner content. See work/i-release/signedInvestigate.log and report 12.

### Matched mobile catalog returns

Prior practice/results 619.9/528.9 ms. Paired reference 549.3/586.4 and candidate 526.8/496.4 ms p75. The candidate's first in-window resource started at p75 417.8/352.7 ms with a 16.4/17.4 ms response span. Long tasks overlapped the navigation window. The biggest measured wait precedes the request. The probe cannot attribute it to a specific render, prefetch, event handler or scheduler. Preserve fresh authenticated topics and profile the click-to-fetch path separately before changing it. Practice remains above 500 ms.
