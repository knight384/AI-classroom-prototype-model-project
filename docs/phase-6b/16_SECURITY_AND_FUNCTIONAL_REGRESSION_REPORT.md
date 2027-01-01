# Local security and compatibility verification

All runs used synthetic accounts. Logs under sibling work/b6, outside Git. Node production build on Windows, one browser worker, loopback disposable signed services, one graph worker per database. Backend controller used project .venv, temporary SQLite, a temporary PostgreSQL cluster with loopback random port and ephemeral credentials and the existing restore_drill.cluster helper. Both database variants are included in one pytest count. No production data or managed calls.

| Scope | Pass | Fail | Skip | Process exit |
|---|---:|---:|---:|---:|
| Focused T/test_auth.py and T/test_classroom_api.py |28|0|0|0|
| Complete backend |380|0|0|0|
| Final focused auth, gateway and session Chromium |15|0|0|0|
| Final focused signed exam reauthentication |1|0|0|0|
| Complete standalone Chromium |54|1|0|1|
| Complete signed Chromium |38|0|0|0|
| Diagnostic classroom expiry reproduction |1|0|0|0|
| Legacy cookie compatibility and masked screenshot checks |2|0|0|0|
| Signed exam screenshot probe |1|0|0|0|
| Empty-field screenshot verification |1|0|0|0|
| Baseline, candidate and single refresh performance drivers |3|0|0|0 each|

Complete suites total **472 passes and one failure**. Count only the three complete rows. One standalone pass is a design truth table, not working MFA. All other rows overlap or are supplemental. The outer PowerShell sequence reports the final command status, so use the individual recorded exits.

**Unresolved failure.** tests/browser/assessment.spec.ts:181 stopped while waiting for Start Ohm's law in setup. Saved error context showed the classroom service temporarily unavailable before the session-expiry action. The original 30 s budget expired. The 1.9 minute recorded test duration is not proof of host suspension. A single isolated copy with request listeners and unchanged assertions passed. Three topic requests were HTTP 200 after 25, 11 and 14 ms. No original request timing evidence to attribute the failure. Keep the failed suite and seek independent hosted confirmation. No retry policy, delay or deadline change.

**Earlier evidence.** Offline npm ci 1, reconciled in 21. Initial frontend typecheck 0 and lint 1 for an effect setting visibility. Moved concealment to form submission. Build, generation and original six auth tests then passed. First extended auth selection 12/1 exit 1, strict alert locator also included the Next announcer. Scoped new assertion to main. New exam probe 0/1 exit 1 because check() required the rejected answer to remain selected. Used keyboard activation and required HTTP 401. Corrected session subset 4/4 and exam 1/1, both 0. Final expanded selections above include provider-outage and post-submission recovery. Existing assertions intact.

**Engineering checks.** Ruff check and format check (186 files), offline uv checks, backend OpenAPI equality, frontend production build, ESLint, TypeScript and generated contract all passed. Generated TypeScript matched checkout. Node emitted a module-type warning and browser harness emitted color warnings. No dependency workaround. No compatible local Firefox or WebKit binary found in the checked Playwright stores. No browser downloads authorized here.

| Requested cases | Evidence and limits |
|---|---|
| 1–13 | T/test_auth.py signs temporary keys, covers malformed and missing claims, wrong signature, issuer, role, audience, time bounds, anonymity, rotation, cooldown, timeout and inactive account. T/test_classroom_api.py exercises signed lifecycle |
| 14–17 | tests/browser/auth.spec.ts, gateway.spec.ts and session.spec.ts. Missing, malformed and foreign origins, forwarded host, cookie flags, duplicate-name helper, concurrent refresh, local login and logout |
| 18–19, 24 | tests/integration/preferences.spec.ts, tutor.spec.ts and study-library.spec.ts. Cross-tab invalidation, delayed response and learner switch. Late cookie application separately simulated |
| 20–23 | PKCE test double, invalid purpose, duplicate code, consumed verifier replay, stale AMR and changed marker. Provider replay store not tested |
| 25–26 | Failed full standalone case and successful diagnostic above. Signed mock expiry via cookie removal, deadline comparison, submission and persisted result after login. No simulated clock extension |
| 27 | Generic credential errors and synthetic fixture checks, local pattern review. No claim about external sinks |

Final local review checked all 44 paths against the inventory, including untracked-file whitespace, source pattern checks, local links and empty Git index. No matches for the selected credential patterns in changed files or the supplied synthetic credential markers in local server logs. Frontend inputs match the tested isolated copies. These checks exclude provider and production infrastructure. Earlier dependency, lint and test failures remain recorded.

## Bounded acceptance remediation

The original standaloneFull output retains the error context, last-run data and two WebP files. No trace archive or host counters were available. Five assessments had passed before the sixth signed in and reached Choose a topic. Its generic alert can indicate a network exception, invalid response or server failure. The 401 and 403 displays differ. The test waits for creation and clicks the start button after navigation. The button never appeared. There is no evidence of a lesson POST. The deliberate expiry step came later.

The preloaded synthetic issuer creates ES256 keys, hosts JWKS in process and supplies static topics after bearer forwarding. The harness waits for login HTTP 200 and additionally API health for signed runs. Login issues a one-hour synthetic token. The active selector chooses a generation and the proxy can refresh GETs. None of this proves the original topic status. No request-level timings, stale selector, concurrent refresh failure, network suspension or resource-pressure evidence was recorded for the original failure. The 8-second gateway budget is a possible failure path. The 1.9 minute test duration alone cannot attribute cause. No change to synchronization, timeouts, retries, assertions or educational behavior.

A separate synthetic pre-fix recovery test failed (0 passed, 1 failed, exit 1, expected 401 and received 200). See [recovery](10_ACCOUNT_RECOVERY_AND_CALLBACK_SECURITY.md). This does not explain the assessment failure. Added three API cases and four browser scenarios. Malformed cookie checks extend an existing test.

| Closeout verification | Pass | Fail | Skip | Exit |
|---|---:|---:|---:|---:|
| Focused backend |31|0|0|0|
| Complete backend, SQLite and disposable PostgreSQL |383|0|0|0|
| Focused Chromium including original expiry |20|0|0|0|
| Signed exam interruption and result recovery |1|0|0|0|
| Previous SDK reader compatibility |1|0|0|0|
| Complete standalone Chromium |59|0|0|0|
| Complete signed Chromium |37|1|0|1|
| Isolated signed second-login diagnostic |1|0|0|0|

Count only complete rows for 479 passes and one failure. One standalone assurance truth table is design-only. The assessment expiry case passed in 6.9 seconds focused and 12.5 seconds in the full run. Concurrent refresh pair 331 ms focused. Signed exam case passed in 42.3 seconds focused with unchanged deadline, sealed questions, denied write and persisted score after reauthentication. Backend test_mock_exams rejects foreign reads with NOT_FOUND. No new live-provider evidence.

**Mandatory failure remains open.** signedFinal, study-library.spec.ts:129 at line 160, exceeded 90 seconds waiting for the active account after the first sign-out and second identity submission. The snapshot showed a pending login button. No successful second login or foreign denial was established in this run. The scenario took 2.7 minutes. Services were still running at teardown. No original transport trace. The earlier deletion-focus test passed. A single diagnostic copy with response listeners, identical steps, assertions and time limits passed in 7.8 seconds including the unavailable message, absent foreign text and 404. Second sign-in GET and POST returned 200 at 30 and 520 ms from the diagnostic start. These are cumulative observations. Neither a host stall nor an application fault is established. Keep the failed run. Next capture monotonic action, provider, account-fetch, event-loop and host timings in one controlled reproduction without recording credentials. No speculative correction or second full run.

Setup evidence — missing DR_PG_BIN exited 1 before backend execution, system path check 2. Used the existing isolated PostgreSQL distribution. Offline npm failed before reconciliation (see document 21). First typecheck exited 2 on a shadowed form parameter, corrected by renaming the local result. Final TypeScript, ESLint, production build, API regeneration and schema equality, Ruff check and format (186 files), offline uv lock and pip check all exited 0. No lock changes. Original performance and screenshots remain historical. Closeout evidence resides in sibling work/b6-close outside Git. Keep private error snapshots local. No trace recording. Complete browser suites ran sequentially with one worker after backend teardown.

## Final bounded verification for owner review

### What the previous failure establishes

The original signedFinal failure was the second signIn invocation at study-library.spec.ts line 160. The first account had signed out and the test had observed the login URL. The helper awaited the active-account text. At the 90-second test deadline the snapshot still showed a pending submit control. The later document checks had not run. Login navigation alone cannot establish cleanup, successful authentication, selection of the new generation or completion of the account redirect. The retained output includes error context and last-run state. Trace recording was off. No original console, network timeline, provider timings, response headers or host resource samples identify the stall. Server startup succeeded and neither service exited during the suite. This does not establish continuous responsiveness.

The signed fixture creates disposable identities, starts the API and one worker on a fresh database and preloads an ephemeral signing key before browser login. The controller waits for API health and the login page. Those probes do not perform account provisioning. The test uses a new synthetic address for the second login. The login action stages credentials, clears visible old generations, selects the new namespace and redirects to the account page. A refresh writes its originating generation only. Reset credentials have separate names and signed recovery claims are excluded from ordinary access. No evidence shows a recovery flow, stale refresh, failed redirect or selector mismatch during the incident. The prior successful diagnostic's cumulative 30/520 ms observations cannot substitute for missing failed-request timing. Neither an application defect, a fixture synchronization defect nor host contention is established.

### New runs only

| Scope | Passed | Failed | Skipped | Exit |
|---|---:|---:|---:|---:|
| Original signed study-library scenario, 7.6 seconds |1|0|0|0|
| Browser auth, gateway and session selection |19|0|0|0|
| API test_auth.py without a configured PostgreSQL DSN |25|0|1|0|
| Missing PostgreSQL isolation case alone, disposable server, 25 deselected |1|0|0|0|
| Complete signed integration |36|2|0|1|

The isolation case completed after the first invocation's fixture skip. No test was disabled. Focused selections overlap existing suites. Preserve 383 backend and 59 standalone passes from the prior checkpoint. Neither complete suite was repeated. The signed rerun is independent of the earlier 37/1 result. The test input tree matched the checkout byte for byte. An extra diagnostic copy was preserved outside discovery. npm ls --offline --all exited 0. No application, fixture, assertion, timeout, retry, dependency, schema or configuration change. One signed run only, with fresh loopback services, a separate database and one Playwright worker after focused checks ended. Evidence stays outside Git under work/b6-close in signedBound, securityBound, bounded-api, bounded-postgres and signedAcceptance logs.

The targeted original scenario completed both logins, rendered the unavailable notice, excluded private page text and required a 404. Focused checks covered a copied recovery bearer, selector-only manipulation, active-generation replacement, stale cookie delivery, simultaneous refresh (325 ms pair), callback replay, subject mismatch, repeated logins and local sign-out during a provider failure. FastAPI rejected signed recovery and mixed methods. The reset action requires a matching verified proof before password update. Account admission afterwards requires a fresh ordinary password sign-in with the same verified subject. These controls do not prove a copied, still-valid bearer is instantly revoked or cover all managed-provider rotation behavior. The MFA truth table is design-only.

### Final decision and failure evidence

The only complete signed run, signedAcceptance, completed in 342.112 seconds at controller level. Both child services were still running before teardown. The previously failed second-login scenario passed again in 7.2 seconds. The earlier deletion-focus check passed. Two different mandatory checks failed. No second complete run or speculative changes.

1. speech.spec.ts:111, assertion at line 149. After starting whiteboard speech and clicking Sign out, Account menu remained present at the five-second deadline. The snapshot showed the Account page, active learner status and Sign out. The later speech cancellation count was never asserted. This is a confirmed user-visible logout postcondition failure. It cannot establish whether cookies were cleared, whether the session remained authorized, whether a stale view was restored, or whether the form reached the server. The shell renders the menu outside the withdrawal guard and the account path keeps its sign-out form. A login navigation with an authenticated subject can redirect to Account. These facts alone do not establish the route taken. Treat the uncertainty as security relevant. A separately approved isolated diagnostic should correlate the logout POST status, redirect sequence, presence of the signed-out selector without its value, fresh protected gateway status and speech cancellation count. Require a signed-out page, 401 and exactly one stop.
2. study-library.spec.ts:93, assertion at line 105. After the local executable rejection, the malformed PDF showed Document accepted and Processing instead of Extraction failed within five seconds. The subsequent preview assertion was not reached. A read-only query of the disposable database matched the document to its job by owner and operation. Both ended failed, one attempt, page_count zero. Job creation to last update was 3.389 seconds. This interval is not the browser assertion window. The component schedules another list request one second after each completed read while pending. Without aligned browser and worker timestamps the cause of the display miss remains open. Next correlate job completion, list status and UI commit times with unchanged assertions. No evidence of content publication.

Keep both error contexts outside Git. No proof of a provider compromise, cross-account disclosure or successful session revocation in the failed flow. Hold draft publication and request a focused remediation decision on logout first and document status second. No additional workload is authorized by this report.

## Targeted investigation after the 36/2 run

All diagnostic copies and timing hooks stayed outside the repository in the local verification workspace. Original Playwright deadlines, assertions, authenticated requests and worker transitions remained intact. No production correction is established by an isolated pass. See [logout evidence](09_LOGOUT_AND_REVOCATION_SECURITY.md#targeted-logout-investigation).

### Document lifecycle

The failed historical run showed Processing and a later failed database row with zero pages. Its 3.389 s job-record interval cannot locate the browser's assertion relative to commit. No original per-poll response or trace. The component schedules the next authenticated list read one second after the previous result while pending. Activity, load error, terminal status or unmount stop scheduling. Cleanup clears the timer and aborts the controller.

In signedObservePDF the real disposable worker and gateway processed the existing malformed synthetic fixture. The loopback API and web login probes returned 200 approximately 20.923 s and 16.896 s before upload. Below are relative milliseconds using the same host clock. Repository method exit follows transaction context exit. These are observed boundaries, not exact SQL commit or CPU times.

| Event | ms from upload request |
|---|---:|
| Acceptance repository entered / returned, document and job together | 163 / 322 |
| POST 202 queued / Queued observed | 331 / 360 |
| Leased worker began processing / processing transaction returned | 543 / 662 |
| Extraction entered / binary subprocess wrapper entered | 662 / 667 |
| First poll request / 200 processing / Processing observed | 1376 / 1455 / 1515 |
| Second poll request / 200 processing | 2522 / 2581 |
| Child wrapper ended / extraction returned control on failure | 2843 / 2844 |
| Fenced job and document failure transaction entered / returned | 2844 / 2868 |
| Third poll request / 200 failed / Extraction failed observed | 3598 / 3637 / 3646 |

One failed attempt, zero published pages by read-only database inspection. The 2176 ms interval includes process startup and strict PDF parsing, below the 15 s subprocess limit. Parser-only duration was not measured. The UI followed persistence by 778 ms, including 9 ms after the failed response. All observed document polls returned 200 without a recorded request failure. No evidence of an ignored terminal response in the prior failure. Scheduling and retrieval can add latency. A later memory sample cannot identify historical CPU or memory pressure.

The signed cancellation probes held consumption of a real list response until the component aborted its signal. Deletion restored upload focus, removed the row and denied page retrieval. Logout also cancelled polling. Study tests cover duplicate handling, withdrawal, cleanup and focus. Backend tests cover stale tutor publication, retries and owner isolation. A malformed PDF is terminal. The documented retry is to delete and upload a readable file.

Both incidents involve authenticated Next requests but logout uses a server action and the library uses worker publication and list polling. No shared failure mechanism was demonstrated. The preserved Phase 6A web input tree matched e0d726b after line-ending normalization. Its existing build passed the same speech and malformed-file tests in 22.5 and 9.1 s using its own synthetic provider and the current API. This is a limited frontend comparison, not a frozen full-stack baseline. Candidate instrumented scenarios passed in 22.0 and 13.4 s. No controlled evidence supports speculative session, parser or polling changes.

### Results of this pass

| Evidence | Pass | Fail | Skip | Exit |
|---|---:|---:|---:|---:|
| signedObserveLogout, narration and protected read | 1 | 0 | 0 | 0 |
| observeRace, logout while refreshing, reload and Back | 1 | 0 | 0 | 0 |
| signedObservePDF, real parser timeline | 1 | 0 | 0 | 0 |
| signedCompare6, Phase 6A web comparison | 2 | 0 | 0 | 0 |
| focused6, auth, study documents and tutor jobs with disposable PostgreSQL and SQLite | 35 | 0 | 0 | 0 |
| signedCancel6, poll disposal on deletion and logout | 2 | 0 | 0 | 0 |
| focused6Web, session, gateway and authentication | 19 | 0 | 0 | 0 |
| signedFocus6, original speech and study-library tests | 6 | 0 | 0 | 0 |
| signedPending6, delayed preference acknowledgement during cross-tab logout | 1 | 0 | 0 | 0 |
| signedDecision6, one complete signed run | 38 | 0 | 0 | 0 |

Do not sum overlapping tests. The assurance truth table is design evidence only. SignedFocus6 exercised the two previously failing assertions in 10.4 s and 9.2 s respectively. SignedPending6 was selected independently by line 131. One complete run followed with fresh services, temporary DB, one graph worker, one browser worker, no competing regression, no retries and unchanged functional deadlines. Only the original specs were discoverable. Local logs remain outside Git in work/b6-close. No diagnostic output is required at runtime.

The one complete signed run finished in 389.714 s at controller level. Both services were running before teardown. Speech replacement and logout passed in 9.5 s, unreadable-file handling in 6.1 s and second-learner handoff in 22.5 s. The current mandatory local regression check passed. The original 37/1 and 36/2 failures remain unexplained. Neither historical defect is proven corrected. Preserve the failed evidence for independent hosted verification.

All 109 checkout web inputs matched the verified build tree. Application and repository test sources unchanged. Only current documentation refreshed. Retain earlier 383 backend, 59 standalone, signed 37/1 and 36/2 and all earlier failures separately. The original assessment and account readiness failures remain unexplained. No repeated full backend or standalone suite. TypeScript, ESLint, production build, API schema equality, generated TypeScript equality, Ruff lint and formatting (186 files), offline uv lock and installed dependency checks, and npm tree consistency passed with exit 0. No new dependencies or migration. Local verification does not approve managed operation.
