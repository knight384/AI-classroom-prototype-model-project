# 22 Functional Regression And Compatibility Report

## Final subprocess investigation · owner review

Sequential local runs on Windows. Counts overlap. No test deadline changes or automatic retries.

| Invocation | Passed | Failed | Skipped | Exit | Seconds |
|---|---:|---:|---:|---:|---:|
| Archived 6C API, signed PDF probes |2|0|0|0|50.257|
| 6D default, signed PDF probes |2|0|0|0|28.713|
| 6D synthetic opt-in, signed PDF probes |2|0|0|0|53.402|
| Focused SQLite and disposable PostgreSQL |48|1|0|1|1195.13|
| Final complete signed default suite |38|0|0|0|244.583|

Additional assertion harnesses exited 0 for ownership and publication checks across three disposable databases and 12 subprocess controls. The latter includes three expected malformed-input exits of 2. No skipped cases. See [timings](23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md).

Focused pytest covered test_admission, test_jobs, test_study_documents, test_authorization and test_study_retention. Only test_jobs.py::test_competing_processes_and_restart_after_claim[postgres] failed. Two concurrent claim children were awaited at line 286. One subprocess.run with timeout=45 at line 275 reached TimeoutExpired in communicate → wait with about −846.422 s remaining. That is a computed remaining budget, not the configured limit. No successful restart assertion can be inferred. The trace does not distinguish parent scheduling, pipe handling, startup or database delays. This child runs a job claim, not PDF extraction. No rerun or test modification.

After pytest exited, fresh local synthetic signed API, disposable database and production web services ran on loopback ports 3751 and 3750. One Playwright worker, unchanged five-second assertions, no probes, competing test workload or admission overrides. Both study-library cases passed (5.4 s and 4.4 s for whole scenarios). Both services were running at teardown. No further full runs. Earlier 36/2 and 37/1 signed outcomes, 405 backend and 59 standalone passes remain separate. Application and test inputs did not change, so unchanged full backend and standalone suites were not repeated.

## Results by process

| Local run | Passed | Failed | Skipped | Exit | Duration |
|---|---:|---:|---:|---:|---|
| pytest with disposable PostgreSQL and SQLite |405|0|0|0|622.33 s|
| Standalone Chromium |59|0|0|0|150.617 s|
| Signed integration |36|2|0|1|777.16 s|
| Isolated signed study library |3|0|0|0|79.70 s|
| Focused authentication with new recovery case |7|0|0|0|78.28 s|
| First admission file |5|1|0|1|44.59 s|
| Admission and job checkpoint |28|1|0|1|148.01 s|
| First signed admission drill |2|1|0|1|27.379 s|
| Corrected mobile scenario |1|0|0|0|15.72 s|

The full backend run is a mixed collection, not 405 per engine. The seven final admission cases are included. Six of the seven focused auth checks overlap standalone. The extra recovery case ran after the full standalone run. The signed drill is a separate opt-in fixture. Do not add overlapping totals. Preserve Phase 6C 398 backend, 59 standalone, 38 signed and 750 embedded authorization checks across 75 operations and two engines.

## Failures and corrections

Both initial database failures were in the new PostgreSQL child process test. The repository translated the driver failure to storage_unavailable. Direct asyncio.run used the default Windows loop. The first correction passed the dialect name postgresql to a helper checking the fixture label postgres, still selecting the wrong loop. Selecting run_database_task directly from the dialect fixed the child path. The final full run passed both engines with the same capacity assertions. No claim about unrelated historical Windows failures.

Both standard and adjusted signed drills passed initially. The upload drill matched two alerts, the intended message and Next's empty route announcer. Scope the original text assertion to the form. The corrected run verified retained file, focus, keyboard suppression and manual recovery with the same key. No assertion deadlines changed. An asyncio connection-lost callback logged WinError 10054 during signed integration. No causal attribution from that event alone.

## Reproduction

Use a fresh local cluster from tests/restore_drill with DR_PG_BIN and a disposable TEST_POSTGRES_DSN passed to python -m pytest -q --tb=short under apps/api. Never target a real database. Use the isolated locked apps/web build with Playwright, one worker, no added retries, browser provider and tests/browser_server on separate loopback ports. Default standalone and playwright.integration.config.ts exercise the historical suites. Set BROWSER_ADMISSION_DRILL=1 for both the API test server and runner and select admission.spec.ts only for pressure tests. STUDY_SCREENSHOTS points outside Git. Run tests/browser/auth.spec.ts for recovery outcomes. Preserve existing browser isolation and a single graph worker per fixture.

## Full signed failure analysis

The unchanged five-second checks at study-library.spec.ts lines 105 and 136 timed out waiting for Extraction failed and Current flows. The Playwright network traces showed accepted uploads (202), then successful list polls (200), no 429 or 503. The successful page request took 1,018 ms and started well after the assertion deadline. Synthetic SQLite job timestamps in UTC show why the expected terminal UI was not yet available.

| Fixture | Full run created → terminal | Full elapsed | Isolated elapsed | State |
|---|---|---:|---:|---|
| Invalid PDF | 18:16:22.468 → 18:16:28.738 |6.270 s|0.919 s|failed, unsupported_document|
| Two-page PDF | 18:17:41.526 → 18:17:53.282 |11.755 s|1.707 s|succeeded|

Each job had one attempt. Full signed ran without the optional pressure guard. Some other checks overlapped this run. The server recorded one Windows transport reset. Neither a host bottleneck nor an application defect is established. The available timestamps include queue, extraction and publication, not independent stage timings. Host CIM metrics were unavailable. No arbitrary delay or test deadline change. No evidence supports rewriting extraction in this phase.

One standalone rerun of the entire signed library file with a fresh fixture passed all three cases. Keep the original full result failed. Before accepting, collect queue wait, child process startup, extraction, commit and UI timestamps on an isolated runner. Preserve traces outside Git. Hold draft publication pending review.

## Bounded acceptance pass · 2027-01-02

All rows below are independent invocations. The probes overlap the full suite. Each used fresh services, one browser worker and unchanged test assertions. No automatic retries. The last run used the normal candidate, no added probes, no opt-in overrides and no competing regression workload.

| Run | Passed | Failed | Skipped | Exit | Seconds |
|---|---:|---:|---:|---:|---:|
| Admission, jobs, study documents, authorization and retention on both engines |49|0|0|0|134.41|
| Archived API with temporary timers |1|1|0|1|63.293|
| Default candidate with temporary timers |1|1|0|1|59.119|
| Opt-in candidate with temporary timers |1|1|0|1|89.076|
| Signed opt-in mobile cooldown and both exam modes |3|0|0|0|53.491|
| Complete signed integration |37|1|0|1|426.604|

The first two probes failed the valid case. The third failed the invalid case. See [the breakdown](23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md). The final full run passed the invalid scenario in 14.8 s including setup, with a 1.625 s database job. The two-page case at study-library.spec.ts line 136 failed the original 5,000 ms first-page assertion. At 12:36:43.633 UTC upload started, HTTP 202 took 321 ms, and the single job ran from its creation at 12:36:43.804 to its successful terminal update at 12:36:49.236. The 5.432 s interval already exceeded the assertion budget. List polls returned 200 in 64, 180, 142, 165 and 419 ms. The first page request began at 12:36:50.010 and returned 200 after 717 ms. No rate denial or WinError 10054 in the fresh API log. The later handoff assertions in this failed case were not reached.

Original traces were reviewed separately. Five invalid and nine valid list polls returned 200. The older processing times remain 6.270 and 11.755 s. No precise cause for that historical slowdown was established. No rerun of the full suite or change to application or tests. A temporary probe indentation error and omitted preparation import were corrected before running the experiments. All diagnostic code, traces and synthetic databases remain outside Git.
