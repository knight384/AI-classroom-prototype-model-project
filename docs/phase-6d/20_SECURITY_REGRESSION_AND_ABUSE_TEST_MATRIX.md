# 20 Security Regression And Abuse Test Matrix

## Final subprocess investigation · owner review

| Check | Outcome | Boundary |
|---|---|---|
| Valid and malformed PDF, three configurations | Six signed probes passed | Five-second assertions preserved |
| Disposable post-run state | All three checks passed, harness exit 0 | Foreign page and original denied, no foreign source pages, failed PDF unavailable to owner retrieval, ready pages in order and page 3 denied |
| Admission, authorization, documents, retention and jobs | 48 passed, one failure, no skips, exit 1 | PostgreSQL competing-process claim and restart remains unverified in this run |
| Fresh signed integration | 38 passed, no skips, exit 0 | Default policy only |

No change to parser containment, child limits, document permissions, reservation accounting, authentication, exam rules or single graph worker per database. Keep the process-recovery gate open. See the [run ledger](22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md).

## Evidence crosswalk

A denotes apps/api/tests/test_admission.py. J denotes test_jobs.py, C test_classroom_api.py and W apps/web/tests/integration/admission.spec.ts. Paths describe representative exercises. Inventory 02 documents classification separately. No general fleet claim.

| Brief cases | Layer and evidence | Remaining boundary |
|---|---|---|
| 1–5 | A boundaries and signed GET documents, second accepted, third rejected, backward time unavailable and exact five-second expiry | Real ingress time and restart |
| 6–7 | A two spawned repository clients contending for one upload slot with disposable database. J simultaneous lesson commands and claims | Separate OS processes at storage layer, not a load-balanced server deployment |
| 8–11 | A signed A/B traffic, forwarded values varied, verified UUID controls outcome. No forwarded source trusted | Positive proxy identity validation requires operator topology |
| 12–15 | A unsigned requests, offline account surrogate, 64 excess aliases, total cap and fixed anonymous key. Browser auth.spec.ts checks provider-facing response classes for synthetic success, missing identity and provider 429 | No tenant controls or real challenge |
| 16–17 | A receipt after process exit, altered payload denied. J classroom replay, C budget after replay | No external service replay assurance |
| 18–20 | A scoped permits after raised error and cancellation, denied upload can later commit, J shutdown and claim restart | Explicit cancellation exception at permit boundary, no claim of all disconnect timings |
| 21–22 | A nonfinite clock 503, liveness, separate bounded timing requests and recovery. W real gateway under upload pressure | No actual fleet outage |
| 23–26 | W both exam modes, deadline, score, repeated receipt, withdrawal and logout. C assessment replay | Synthetic saturation limited to upload class |
| 27 | Standalone poller respects Retry-After and immediate abort. Signed study flow protects pending work | Cross-tab pacing still open |
| 28–29 | A log canaries, private no-store, code and seconds. W gateway header and preserved manual retry | Live log collectors unverified |
| 30 | A, C and J mixed-engine run, plus SQLite browser fixtures | Linked deployment not tested |

## PDF admission and security evidence

The focused suite includes the two-process single-slot race, independent owner access, altered replay, restart, withdrawal, cancellation, worker recovery, counter expiry, stale fences and busy sweeps. The opt-in browser drill passed manual keyboard retry using the original upload identity, preserved file, no automatic resubmit, bounded Retry-After, both examination modes, same-score receipt replay, deletion and logout. The full run passed reauthentication, account cleanup, original upload focus and the invalid file test. No separate proof of a switch mid-cooldown or arbitrary sustained load.

After all runs an external read-only exercise of the current repository interfaces on four disposable SQLite fixtures exited 0. For every pair, the invalid document was failed, zero pages and zero eligible retrieval excerpts. The two-page document was ready with exactly two ordered pages, readable by its owner. The third page was unavailable. The opposite synthetic owner could not retrieve pages, sources or original bytes. No invalid-document source was eligible to produce a citation. No tutor jobs were issued by the instrumented scenarios. Job rows showed one attempt and null lease owner and deadline at termination. No production or managed data used.

The controlled tests show progress and eventual settlement, not a guarantee against starvation under arbitrary load. The existing command and queue limits, cleanup scheduling, parser timeout and one graph worker per database remain unchanged.
