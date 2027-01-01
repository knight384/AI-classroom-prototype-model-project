# Functional regression and failure ledger

Run on Windows in an isolated work/g7 copy of the web source with the existing dependency tree, production Next build, one Chromium worker, local signing fixture and synthetic accounts. Signed tests call the real application gateway, API and disposable database. Backend uses pytest -q --tb=short and a temporary local PostgreSQL cluster alongside SQLite. No paid inference or live identity service.

| Evidence | Result | Exit |
|---|---|---|
| [5G.6 ledger](../phase-5g6/14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) | Historical 362 + 48 + 27 = 437, including its separate failure history | 0 final runs |
| target.log | 7 targeted migration and contract passes before final boolean-rate guard | 0 |
| full.log | Interrupted after 30 markers. No final count | unavailable |
| full2.log | 366 passed in 182.61 s | 0 |
| standalone.log | 48 passed in 1.7 min | 0 |
| signedPrefs.log | 1 passed, 2 failed. Open account overlay interfered with page logout and text locator matched both conflict status and button | 1 |
| signedPrefs2.log | 3 passed after Escape on account page and role-specific reload locator. 1 failed expecting active discussion after explicit memory clear | 1 |
| signedPrefs3.log | 2 passed. Verify answer before clear and expired lesson afterward. Independent Chromium profile restored guide across workspace and timed exam | 0 |
| signedAll.log | 31 passed, 1 failed. Session change matched both settings status and tutor alert | 1 |
| signedLogout.log | 1 failed at initial sign-in. Loopback connection refused during teardown. Cause of local server loss unconfirmed | 1 |
| signedFinal.log | 32 passed in 3.5 min. Both services live before teardown. Tutor checks visible main alert, removes old transcript and verifies empty new owner | 0 |

Final complete suites total **446 passes** with no reported skips. Exclude overlapping scenarios, native drill tests, measurements and older runs. No deadline or retry relaxation. Active and queued tutor withdrawal observations after DELETE were 40 and 42 ms. These are synthetic DOM observations.

Initial Ruff import order and wrapping findings corrected. API Ruff check and format passed (186 files). OpenAPI regeneration matched. uv offline lock resolved 77 packages and installed compatibility checked 75. Initial build exited 1 on a test PerformanceEntry property. Compute end from start plus duration. Corrected build, typecheck, lint, npm ls --offline --all and generated TypeScript comparison passed, exit 0. Independent infra Ruff invocation from apps/api inherited unrelated API formatting rules and flagged imports and wrapping. Both drill files pass their repository-root lint and format checks.

## Final targeted checks

After the full suites, a mobile restoration measurement identified a wrapping header. [Before and after](13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md). The only additional application changes were to the guide trigger and its narrow layout. Added a header height assertion. Final Next production build, TypeScript, ESLint, offline npm tree and regenerated types all passed (check4, exit 0). A prior scratch sync stopped on a CSS extension guard. The stale check3 build is excluded. Final signedHeader passed 5, standalone header passed 16, exit 0 each. These overlap the complete counts. No full suite rerun after the presentation-only adjustment.

Separate native PostgreSQL and drill controls passed 6 in 50.61 s, exit 0. One unknown postgres marker warning under the infra test root. Both cold application cases executed. No Docker, staging or production verification inferred.
