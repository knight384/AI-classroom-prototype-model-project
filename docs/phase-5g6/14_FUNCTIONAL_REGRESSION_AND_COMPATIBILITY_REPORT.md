# Functional regression and compatibility report

## Reproduction

Windows, production-mode Next builds in isolated copies. Existing locked dependencies, local test auth provider, synthetic learners and loopback services only. Clone the web project contents into an isolated work directory with its package lock and generated API input under a sibling api directory. Use npm run build, npm run typecheck, npm run lint, npm ls --offline --all and npm run generate:api. Compare generated files byte for byte. Playwright uses --workers=1 with the repository standalone and integration configurations and the project test providers. The local verify.py wrapper starts one server set per invocation. No application timeouts, Playwright deadlines or retry policy changed. Backend uses pytest -q --tb=short and the existing restore_drill temporary PostgreSQL cluster with TEST_POSTGRES_DSN. One graph worker per database.

## Preserved evidence

Under the sibling work/g6 directory, outside Git. Original Phase 5G.5 complete 434 passes, 37 overlapping and 4 corrected artwork checks stay separate.

| Evidence | Result | Exit |
|---|---|---:|
| backend.log | First setup missing DR_PG_BIN. No suite result | 1 |
| full.log | 361 pass, 1 failed in 519.52 s. PostgreSQL tutor process exit case raised subprocess.TimeoutExpired | 1 |
| recovery.log | Same case, same 60 s deadline, fresh cluster, 1 passed in 7.65 s | 0 |
| initial-lint.log | Unused context default parameter. Corrected typed default | 1 |
| check.log | Next production build, TypeScript, ESLint, offline npm dependency tree and generated API comparison | 0 each |
| signedSpeech.log | First two T10 cases passed | 0 |
| standalone.log | 46 passed, 2 failed. Reading preference check matched a second legend. Catalog integrity test stopped at sign-in before opening the picker | 1 |
| standaloneFixed.log | 30 passed, 18 failed. Practice legend assertion corrected and passed. Gateway test stalled at sign-in, then 17 refused loopback navigations | 1 |
| signedAll.log | 26 passed in 201.76 s harness time including timed exam and withdrawal. Before adding the route and sign-out case | 0 |
| updated-types.log and updated-lint.log | Final test edits included | 0 each |
| signedEmpty6.log and signedGeom6.log | One probe each. Isolated geometric build passed | 0 each |

Initial subprocess wait reported negative remaining time. This is evidence of an exhausted deadline, not proof of host contention or a worker bug. The first standalone server log includes a redirect ECONNRESET. No correlation identifier proves which request triggered it. The second listener became unavailable. No definitive shutdown cause was established. The correction scoped the existing accessible-description check to #practice legend, preserving its expected text. No assertions removed.

Ruff check and format (183 files) and in-memory OpenAPI comparison with the checked-in JSON all exited 0. uv pip check and uv lock --check initially exited 2 on a sandbox interpreter-cache write error, then both exited 0 offline with a dedicated cache (75 installed packages and 77 resolved). Existing Node module-type reparse and console-color warnings preserved. No new hosted CI claim.

## Clean host follow-up

Isolated g6-clean build with empty manifest and service exit diagnostics. Browser runs sequential, one worker, original deadlines. Production build exited 0. standaloneHost passed all 48 in 150.599 s (exit 0) including the original guide and corrected practice tests. The signedHost expansion to 27 cases recorded 20 passes, 7 failures, exit 1 in 446.306 s. It does not supersede the 26-case result as a pass.

* The speech controls test and guide attribution test failed signing back in for disposable cleanup (learner.ts line 28). Keep both failures. The local speech trace reached the final overlap check before cleanup.
* The new replacement test reached the switch between readers and then attempted to use a closed navigation drawer at the suite's 390 px viewport. Corrected the test to open Menu and use its visible dialog link. No product workaround.
* Four cases then reported refused sign-in connections. The wrapper recorded Next exit 3221226505 (0xC0000409) before cleanup and the API still running. No matching application event established the crash mechanism. Do not infer application safety or a specific OS cause from the code. Keep traces, logs, recovery and replacement outcomes separate. Investigate recurrence on a controlled Windows host with process diagnostics before release.

The separate clean disposable PostgreSQL and SQLite run passed all 362 in 446.90 s with exit 0, including the tutor recovery case. The combined host wrapper returned 1 because signedHost failed.

After the mobile drawer correction, python verify.py signedFollowup 39522 speech.spec tutor.spec visuals.spec passed all 9 in 71.914 s, exit 0. Both services were running before normal cleanup. This only covers the affected files.

## Final disposition

Final test source checked again with npm run typecheck and ESLint on speech.spec.ts, both exit 0. The complete corrected signedFinal run on the empty release build passed 27/27 in 244.539 s, exit 0, both services still running at cleanup. All three final complete runs used g6-clean, with the signed run after the final test-only mobile navigation edit. Final complete regression runs passed 362 backend, 48 standalone Chromium and 27 signed Chromium cases (437 total, exit 0 each). Counts exclude focused and historical runs. T10 is conditional on device and manual evidence.
