# 13 Functional Regression And Compatibility Report

Local Windows run against isolated web copy, production Next build and existing API checkout. Sequential full suites. Playwright uses one worker and synthetic fixtures. Signed integration exercises the actual gateway, disposable learner storage and local deterministic services. No live Gemini or Supabase verification.

| Run | Passed | Failed | Exit |
|---|---:|---:|---:|
| Initial focused browser |3|1|1|
| Focused signed |5|0|0|
| Corrected mobile case |1|0|0|
| Complete standalone Chromium |45|0|0|
| Complete signed Chromium |24|0|0|
| Complete pytest with SQLite and disposable PostgreSQL |362|0|0|
| Separate signed seven-guide active mock probe |1|0|0|

**431 complete-suite passes**, zero reported skips. Focused and supplemental work excluded. Full browser runner times 107.482 s and 181.769 s. Pytest reported 245.35 s. Local logs in ../work/g4: focus.log, signedFocus.log, mobile.log, standalone.log, signedAll.log, full.log, signedSeven.log and runs.log. No unchanged full suite repeated.

Selecting a guide before the existing mobile test left a second legend in the closed dialog. The global locator failed strictness. Both question focus assertions now use #practice legend. The corrected case and full run passed without deadline or behavioral changes. The seven-guide supplemental browser probe used one active attempt, verified unchanged question text, no composer or correct-answer label, paused state and zero classroom writes across all seven, then read the same questions, null score and original deadline. It did not attempt external tutoring.

The [5H results](../phase-5h/15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) remain separate. Original 23/24 then isolated flashcard pass, later 22/24 then focused exam and tutor passes. All three cases passed here. Earlier unconfirmed causes remain unconfirmed. Foundation 52974927580 covers the merged baseline only.

Commands used existing pytest -q --tb=short with local cluster fixture, Playwright test --workers=1 (signed config separately), Ruff check and format --check (183 files), uv lock --check --offline, uv sync --locked --offline --check, application OpenAPI comparison, npm run build, typecheck, lint, generate:api plus byte comparison and npm ls --offline --all. All static and build checks exited 0. Lint and typecheck were repeated after test edits. Offline consistency is not a vulnerability scan.
