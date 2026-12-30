# 11 Functional Regression And Compatibility Report

## Local Windows regression

| Check | Result | Exit | Time |
|---|---|---|---|
| pytest with isolated PostgreSQL and SQLite | 357 passed | 0 | 344.47s |
| Production build | passed | 0 | 11.879s |
| ESLint | passed | 0 | 8.638s |
| Next typegen and tsc | passed | 0 | 4.641s |
| Focused Chromium | 5 passed | 0 | 12.482s |
| Signed integration | 16 passed | 0 | 110.494s |
| Standalone Chromium | 41 passed | 0 | 92.001s |
| Focused after additional settled dark color assertion | 5 passed | 0 | 12.036s |

Final complete suites total 414 passes, no skips or failures. Signed dashboard coverage follows an owned practice through resume, deterministic scoring and reopening the result. A final history read confirms exactly one lesson. Browser times include Playwright process overhead after server readiness. Focused counts overlap the standalone suite. The final extra assertion and screenshot stabilization were verified separately with repeat lint and type checks, both exit 0. The final rebuild and both complete browser runs included this assertion. All 95 tracked or newly added web files matched the final isolated copy in a byte comparison.

Ruff lint and format passed (182 files). FastAPI OpenAPI matched the committed schema and openapi-typescript 7.13.0 reproduced the generated contract after newline normalization. Offline uv lock and sync checks resolved 77 and checked 75 packages. Node 24.15.0 and npm 11.12.1. Offline npm ls exited 0. Compared 293 npm lock entries with installed versions, no mismatches or missing required packages. No package files changed. Individual timings for these checks were not collected.

## Diagnostic history

An initial browser launcher used the wrong relative working directory and exited 1 before running tests. The corrected first focused pass (13.797s) had two passes and two failures, and its concurrent code snapshot in the full standalone run (104.324s) had 38 passes and two failures, both exit 1. The newly added selectors matched both the Next route announcer and the page alert, and both preference help and disclosure text. Scoped to main alert and exact account summary. Four targeted checks then passed in 13.646s, exit 0. The preliminary signed regression passed 15 in 125.188s, exit 0. Added the readiness and signed continuity scenarios for final verification. No deadlines extended or prior assertions removed.

Before the layout correction, the focused, standalone and signed suites also passed 5, 41 and 16 cases in 15.121s, 101.046s and 114.261s respectively with exit 0. These repeated tests are excluded from totals.

No hosted results are claimed for uncommitted changes. Disposable synthetic auth, real loopback gateway and single worker for each signed database. No live learners or provider calls.
