# Regression evidence

Windows, disposable SQLite and PostgreSQL for backend, synthetic browser provider and isolated signed SQLite worker for integration. Production Next build in a disposable copy using existing locked dependency versions. No dependency manifest changes.

| Check | Outcome | Seconds | Exit |
|---|---|---|---|
| ESLint | clean | 45.366 | 0 |
| Next typegen and tsc | pass | 43.919 | 0 |
| Production build | pass | 15.243 | 0 |
| Standalone Chromium | 31 including four design tests | 280.701 | 0 |
| Signed integration alone | 14 | 132.348 | 0 |
| Screenshot matrix | 18 | 88.353 | 0 |
| Additional UI states | 1 | 13.519 | 0 |
| Backend | 351 | 325.11 | 0 |
| Ruff lint and format | clean, 180 formatted | 0.112 and 0.111 | 0 |
| OpenAPI and generated TypeScript | unchanged | 6.368 and 2.478 | 0 |
| Offline uv lock and sync checks | 77 resolved, 75 checked | 0.150 and 0.165 | 0 |

Initial disposable runtime-only copy lacked PostCSS. Rebuilt with local development modules matching lock versions and fresh build cache. Initial browser resolution failed before selecting the available Chromium 1255 headless shell. Two early test server pairs needed scoped cleanup. A combined 709.378s run exited 1 with 14 functional passes, 18 mask errors and one performance timeout. Corrected capture, timing and regression runs were separate. Existing deadlines and assertions unchanged. Hosted CI for the changes remains pending.
