# 24 Functional Regression And Compatibility Report

## Independent local results for 6C

| Run | Passed | Failed | Skipped | Exit | Seconds |
|---|---:|---:|---:|---:|---:|
| Full pytest with temporary PostgreSQL and SQLite |398|0|0|0|330.13|
| Standalone Chromium |59|0|0|0|116.888|
| Signed integration Chromium |38|0|0|0|197.936|
| Signed capture subset |3|0|0|0|15.554|
| Authorization, jobs and retention checkpoint |32|0|0|0|47.25|
| Expanded authorization checkpoint |11|0|0|0|15.71|
| Added concurrent graph and interruption cases |4|0|0|0|5.69|

After that full run only test assertions and documentation changed. Additional foreign note export, edit and delete, tutor synchronous and queued request, checklist create, completion, move and goal removal denials ran in test_classroom_api and test_study_documents. The first launcher lacked DR_PG_BIN and exited 1 before collection. Pointing it at existing PostgreSQL binaries yielded 7 passed, 0 failed, 0 skipped, exit 0 in 16.14 seconds. This is overlapping evidence.

495 full functional passes, not counting overlapping subsets. pytest is one mixed-engine collection with parametrized and engine-independent cases, not 398 per engine. The last filtered run deselected 11 cases. Prior 6B counts 383, 59 and 38 and earlier failure evidence remain historical.

Before correction the filtered local run recorded two passes, two failures, three deselections and exit 1. A mismatched job kind could renew and a continuously occupied worker did not revisit expiry. Initial lint findings on imports and long lines were corrected. No assertions or deadlines weakened.

Reproduce from apps/api with an empty disposable PostgreSQL cluster using the restore_drill cluster helper, a generated local secret and TEST_POSTGRES_DSN scoped to the child, then run python -m pytest -q --tb=short. Never target a shared database. Browser runs used a clean web copy, one Chromium worker, synthetic ES256, local JWKS and synthetic provider in the integrated fixture. Capture instrumentation was separate from full discovery. See [dependency checks](28_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md). No hosted candidate CI, real learner or managed provider claim.
