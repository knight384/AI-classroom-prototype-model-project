# 15 Functional Regression And Compatibility Report

## Timing accommodation verification · local working tree

**Focused cross-engine evidence.** The signed adjusted timing case passed in WebKit (1, exit 0) and host Firefox (1, exit 0). The initial sandbox Firefox attempt failed at launch before navigation (1 failed, exit 1, InstallerPrefs registry error followed by process exit 3221225477). The same case ran unchanged on the host. These checks overlap Chromium coverage and do not establish full engine or device acceptance.

**456 local regression passes** on 8007e97 plus the preserved working tree. Backend 371 (SQLite and PostgreSQL), standalone Chromium 49 and signed Chromium 36. All three exited 0 with no failures or skips. One browser worker, sequential suites, synthetic learners and loopback services. Preserve the historical 448 and all unsuccessful runs separately.

These are overlapping diagnostics. Do not add them to the full runs or the prior 448 passes. Files are retained in the isolated h-timing workspace, outside Git.

| Check | Actual result | Exit |
|---|---|---:|
| Initial mock backend (focused.log) | 5 passed, 2 failed before child verification because the Windows pipe could not encode Ω | 1 |
| Explicit UTF-8 bytes (focused2.log) | 7 passed across shared contracts, SQLite and real PostgreSQL, including fresh process receipt recovery | 0 |
| First web build (initial-build.log) | Test helper called remove on Node and failed TypeScript validation | 1 |
| Corrected production build, typecheck, ESLint, npm ls --offline --all, API generation | All passed, generated types matched byte for byte | 0 each |
| Signed mock and preference cases (signedFocus.log) | 8 passed, 1 failed. Test expected a paused guide with no guide selected. Snapshot showed Choose guide and the running adjusted exam | 1 |
| Selected Tavi before asserting paused guidance, added lost start acknowledgement (signedFixed.log) | 4 signed mock cases passed. Typecheck and changed-spec lint passed | 0 each |
| Ruff check and format, offline uv lock and pip checks, OpenAPI comparison | Passed, 186 Python files checked for formatting, 77 resolved and 75 installed packages checked | 0 each |

The signed tests use the real gateway with disposable learner identities. The acknowledgement test forwards the request to the server, discards its successful response, then checks the same ID, deadline and single history entry. The child interpreter test reads an already committed record. Neither simulates a database crash during commit. Replayed start and submit, stale answers, owner separation, clock skew, expiry immediately before and at the deadline, identical fixed-snapshot grades, 5/15/90/149/150, 151 rejection and 20 → 200 policy changes are covered across the suites. No claims about live services, native speech or real-time endurance follow from these tests.

The full run used full.log (401.05 seconds), standalone.log (2.1 minutes) and signedAll.log (5.8 minutes). The orchestration process exited 0. Cross-engine logs are signedWebkit.log, signedFirefox.log and signedFirefoxHost.log. Keep failed traces isolated.

## Earlier verification

Historical complete regression 429 passes, unchanged. Current local production build from an isolated web source copy and disposable loopback providers, one Playwright worker. Backend includes local PostgreSQL and SQLite. No live providers or real learners.

| Run | Pass | Fail | Exit |
|---|---:|---:|---:|
| pytest, 995.01 seconds |362|0|0|
| Standalone Chromium |44|0|0|
| Signed Chromium |23|1|1|
| Isolated decks.spec.ts:126 |1|0|0|
| Focused design and guides |10|0|0|
| Focused signed mock, tutor and visuals |7|0|0|

429 of 430 passed in the full runs. No skips reported. All 430 have pass evidence across attempts. Do not add overlapping focused cases, zoom, matrix or probes to this total. Browser suites ran sequentially but overlapped pytest. Browser runner subprocess exits above take precedence over wrapper exits. See [cross-browser launch failure and rerun](12_CROSS_BROWSER_AND_DEVICE_VERIFICATION.md).

In the generated drafts case, two Open source page 1 links were expected, zero observed within 5000 ms. The document card-jobs POST returned 202 in 2038 ms. Two subsequent reads returned 200 in 361 and 233 ms. HTTP success cannot establish draft readiness. After backend shutdown the unchanged case passed in 15.2 seconds on a fresh signed fixture. No code, retries or deadlines changed to obtain the pass. Contention and worker or UI latency are possible, cause unknown. Preserve the original signedAll-results trace privately. Seek a clean sequential signed run before merge and correlate worker completion with render timestamps if it recurs.

Local evidence under ../work/h-review includes full.log, standalone.log, signedAll.log, signedIsolated.log, focus.log, signedFocus.log and runs.log. Ruff check and format check (183 files), offline uv lock and sync checks, OpenAPI comparison, Next build, typecheck, ESLint, offline npm ls and generated API byte comparison all succeeded (exit 0). No dependency changes. The web project uses ESLint, no new formatter introduced.

## Bounded owner closeout · supersedes the recommendation to run the suite again

One additional complete signed run on the final application. Compared all 98 tracked web files byte for byte with the isolated production workspace before starting. Fresh synthetic signed services and database, loopback ports 39701–39702, one Playwright worker, separate screenshot directory, no concurrent regression or build workload launched. External host load was not controlled. No changes to deadlines, retries, server policy or application code. Earlier results, traces and screenshots retained.

| Evidence in ../work/h-review | Passed | Failed | Exit |
|---|---:|---:|---:|
| signedClose.log, complete, 537.834 s runner |22|2|1|
| signedCloseFocus.log, goal and mock |2|0|0|
| signedCloseTutor.log, cited page |1|0|0|

No skips. Focused cases overlap. First focused filter also matched mock-exams and missed Tutor, so the exact Tutor title ran separately. No second complete run. ESLint for the edited spec and web typecheck both exited 0. Backend and standalone suites unchanged and not repeated.

- **Flashcards.** decks.spec.ts:126 passed in 32.9 s with the original deadline. Prior trace shows document readiness 404 then 200, card generation 202 and two poll responses 200. Response codes alone do not prove links were rendered. Original timeout did not recur. No confirmed root cause or justified runtime change.
- **Goal preview.** In exams.spec.ts:3 the bare 60-minute substring also matched the 15–360 hint. Preview could start against the previous revision. Edit returned 200 in 142 ms. Preview started 83 ms after edit began and ended with net::ERR_ABORTED. Trace snapshots show calculating before the new save notice. ExamPlan is keyed by revision and aborts on unmount. The test now requires the named saved article and a word-bounded 60-minute value before preview. Both existing preview assertions remain. Corrected goal passed in 9.2 s and timed mock in 7.0 s. This fixes premature test interaction. No change to the product's handling of rapid clicks during an edit.
- **Tutor.** tutor.spec.ts:31 exhausted the 90 s case budget waiting to fill Conversation title after reload. Document readiness returned 200 and /tutor reload returned 200 in 1028 ms. Conversation and document reads were aborted. A final Account snapshot can include cleanup sign-in, so it cannot prove an application redirect. The unchanged scenario passed separately in 13.7 s. Cause remains open. If repeated, correlate navigation and hydration with request cancellation and service timings before changing application behavior.

Keep signedAll-results and signedClose-results traces local and private. No green full run claimed. Seek a clean signed result through normal review CI before merge.

## Final 5H review · PR 50 baseline

Historical 5G.7 evidence remains 366 + 48 + 32 = 446 and its 21 overlapping header checks. Earlier H failures and corrections above remain historical. The following are new Windows observations at baseline 8007e97 plus local edits. The successful hosted workflow covers only the baseline.

Use the existing dependency locks, production Next build in an isolated source copy, Playwright with one worker, synthetic local signing, loopback services and one graph worker per database. The API run uses pytest -q --tb=short with TEST_POSTGRES_DSN from a disposable cluster. Local logs and test harnesses under sibling work/h-final. Browser traces stay private.

| Final full suite | Result | Exit |
|---|---|---|
| Backend SQLite and real PostgreSQL | 366 passed, 327.00 s | 0 |
| Chromium standalone | 49 passed, 105.352 s including runner | 0 |
| Signed gateway, API and worker | 33 passed, 201.874 s including runner | 0 |

**448 complete-suite passes**, zero failures or reported skips. Excludes all overlapping focused runs and historical results. Final active and queued withdrawal observations were 51 and 54 ms from DELETE response, including test observation. Additional native zoom checks passed 2, target spacing probes passed 3 and the skip-link follow-up passed 1, each command exit 0.

### Focused and diagnostic ledger

| Run | Observed | Exit |
|---|---|---|
| target | New guide test failed 1. First Escape cleared the search. Now assert clear then dismissal and focus return | 1 |
| keyboard | Corrected all-seven test passed 1 | 0 |
| signedTarget | 2 passed, reset and tab conflict | 0 |
| signedMatrix | 3 passed including two theme sweeps and Chrome. Edge exited before attachment, 1 failed | 1 |
| signedEdge | Host Edge 1 passed | 0 |
| signedExtra | Active practice in both themes plus three native zoom checks, 5 passed | 0 |
| signedEngines / 2 / 3 | Test-only bootstrap errors, missing Chromium in separate engine directory (2 setup failures), invalid worker option scope, then malformed generated harness. No product pass | 1 each |
| signedEngines4 | Firefox startup timeout and WebKit save failure, 2 failed | 1 |
| signedFirefox | Isolated host Firefox passed 1 | 0 |
| signedEvents / signedEvent2 | WebKit reproduced twice, 1 failed each. Corrected event observer to select the outer disclosure on the second run | 1 each |
| signedCrossFinal | Firefox and WebKit passed both corrected settings paths | 0 |
| signedVoiceEdge | Muted Edge whiteboard speech browser events, 1 passed | 0 |
| signedSpeech / signedSpeech2 | 1 failed waiting for a checklist-only reader in preview, then 1 passed with saved checklist | 1 / 0 |
| signedMenu | 6 preference checks passed including blur ordering | 0 |
| signedProbe | 1 mobile lifecycle and transfer sample passed | 0 |
| signedContrast | 3 passed including both theme samples and navigation | 0 |

No retry policy or deadline increases. Initial sandbox download of optional engines failed (exit 1). Host provisioning succeeded (exit 0). Both frontend build passes included production build, TypeScript, ESLint, npm ls --offline --all and regenerated API declarations compared byte for byte (all exit 0). API OpenAPI comparison, Ruff lint and format (186 files), uv lock --check --offline (77 resolved) and uv pip check --offline (75 installed) all exited 0. No additional schema or recovery run outside full regression. No deployment or live-provider claims.

Final checks covered 28 changed text files, 182 relative documentation link occurrences, common secret and absolute-path patterns and Git whitespace. The index was empty. No package, lockfile or production artwork modifications. These targeted pattern checks do not replace a dedicated security audit.
