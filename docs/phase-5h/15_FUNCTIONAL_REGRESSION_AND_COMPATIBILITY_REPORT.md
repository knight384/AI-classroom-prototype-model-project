# 15 Functional Regression And Compatibility Report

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
