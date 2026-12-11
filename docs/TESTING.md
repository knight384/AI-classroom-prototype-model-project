# Test strategy

Use synthetic learners and reviewed Ohm's law and electric power fixtures. Keep CI deterministic. Run live provider tests under an explicit opt-in with a budget and separate credentials.

| Layer | Required coverage |
| --- | --- |
| Unit | Exact question/answer ID sets, duplicate options, invalid keys, all-correct skips Tracker, strict note-to-question mapping, relevance ordering and correct retest suppression. |
| Graph | Synchronization barrier proves both branch calls begin before either is released, join runs once, invalid branch fails, reopen saver and resume, replay does not repeat authorized business effects. Use invocation counters and events. |
| Persistence | Migrations from empty and previous schemas. Crash before/after checkpoint publication, submission acceptance, and result commit. Recovery reconciles each. Test concurrent submissions, stale leases, memory clear while graph runs and two-owner fixtures. Use real Postgres for lock behavior. |
| HTTP | OpenAPI snapshot/type diff, valid and invalid JWTs, cross-user 404, answer-key leak test for every pre-submit payload including errors, stale gate/idempotency conflict, durable acknowledgment, rate limit and no-store. |
| Browser | Sign in, load, reload paused quiz, submit, reopen results, second lesson retest, clear memory, expired login, timeouts and duplicate tab. Run on mobile viewport and with keyboard. |
| Content | Review explanation accuracy, false-premise correction, unambiguous questions, answer key correctness, misconception uncertainty and relevance of retest. Include fixed-condition circuit examples, fan-regulator caveats, prompt injection and malformed output. |
| Operations | Force quota/timeouts, kill a worker, recover queued work, restore a backup and reapply erasures, test schema/graph version coexistence. Inspect logs for credentials or content. |

PR CI runs lint, type checks, unit, API and database tests. Release CI runs build/container smoke, browser suite, PostgreSQL recovery/fencing and staging checks. Pilot gate requires zero known incorrect keys in the reviewed sample and zero known access or answer-key leaks. Record actual latency, cost, response validity, and sample size before setting release targets.

## Phase 2A provider verification

From `apps/api`, run `uv run --locked pytest tests/test_providers.py -q` for the isolated provider suite. The suite simulates SDK responses, upstream errors, retry hints, cancellation, contention and cleanup. Run the full pytest suite with a disposable PostgreSQL DSN for Phase 1 regression evidence. Live execution remains opt-in through `uv run --locked python -m experiments.gemini_smoke`. A missing API key is a blocked result. Mock output demonstrates adapter behavior. Use reviewed fixtures to assess factual correctness.

## Phase 2B agent verification

From `apps/api`, run `uv run --locked pytest tests/test_classroom_agents.py`. Synthetic Ohm's law fixtures emulate the provider's strict JSON validation. Cover prompt data separation, ID matching, learner DTO projection, correction budgets, no-call grading, cancellation and evidence linkage. The full suite also covers the Phase 1 database and Phase 2A provider regressions. Independent content review and a credentialed Gemini run remain necessary to assess factual quality.

## Phase 2C workflow verification

From `apps/api`, run `uv run --locked pytest tests/test_classroom_workflow.py -ra`. A synchronization barrier proves both branches start before either completes. The recovery tests launch separate Python processes with real SQLite and, when `TEST_POSTGRES_DSN` is set, PostgreSQL. A generation-rejecting simulated provider in the resume process proves the paused assessment is reused. The suite also checks cancellation, replay conflicts, redacted failures and private quiz projections. Run the full suite for earlier phase regressions.

## Phase 2D business persistence verification

From `apps/api`, run `uv run --locked pytest tests/test_persistence.py -ra`. SQLite cases use disposable files. PostgreSQL cases require `TEST_POSTGRES_DSN` for an isolated test database with schema creation rights. Tests create and drop only their generated schemas. The suite checks upgrades, concurrent independent sessions, transactional rollback, owner scoping, memory evidence, and restart recovery across business and checkpoint storage. Run the full suite for Phase 1 through 2C regressions.

## Phase 2E adaptive verification

From `apps/api`, run `uv run --locked pytest tests/test_adaptive.py -ra`. Use the same disposable PostgreSQL DSN as the persistence suite to exercise both dialects. Synthetic two-lesson tests cover related and unrelated topics, correct and incorrect retests, failure to generate feedback, copied question rejection, concurrent persistence, late evidence and checkpoint reopening. Run the full suite for the verification gate. Simulated provider tests exercise the policy and provide no factual-quality evidence.


## Integrated classroom verification

Application cases run on both business backends when TEST_POSTGRES_DSN is set. They cover trusted owner isolation, singleton admission, durable assessment projections, replay, schema drift and accepted grades after checkpoint loss. They complement the existing durable cross-process recovery, parallel graph, transaction failure and two-lesson adaptive cases. See the [Phase 2F report](PHASE_2F_REPORT.md) for executed results and the [evaluation guide](EDUCATIONAL_EVALUATION.md) for offline and opt-in workloads.


## Phase 3A authentication

Phase 3A uses generated asymmetric keys and an isolated JWKS transport in pytest. Browser tests exercise the Next.js flow using synthetic responses supplied only by the test process. See the [Phase 3A report](PHASE_3A_REPORT.md) for results and the [opt-in live check](SUPABASE_AUTH_SETUP.md).

From apps/web, run the browser suite against the built app with Playwright Chromium.

```powershell
npm.cmd run build
npx.cmd playwright install chromium --only-shell
npm.cmd run test:auth -- --workers=1
```


## Phase 3B durable jobs

Use uv run --locked pytest tests/test_jobs.py -ra with a disposable TEST_POSTGRES_DSN for both queue backends. The suite includes competing subprocesses, synthetic provider failure, durable retries, ownership fences and separate PostgreSQL advisory-connection termination. See the [Phase 3B report](PHASE_3B_REPORT.md).


## Phase 3C classroom API

Phase 3C test_classroom_api.py runs the authenticated API-to-worker path with disposable SQLite and PostgreSQL. Chromium exercises the same-origin gateway using the existing synthetic provider transport, plus the six existing authentication cases. See the [Phase 3C report](PHASE_3C_REPORT.md).


## Phase 3D classroom workspace

The Playwright workspace tests use the explicit synthetic provider. Set WORKSPACE_SCREENSHOTS to an output directory to capture the actual browser surfaces.

## Phase 3E assessment experience

The Chromium assessment suite exercises the same-origin gateway with an explicit synthetic transport. The backend API-to-worker suite separately verifies durable persistence and adaptive retesting on real SQLite and PostgreSQL. Set ASSESSMENT_SCREENSHOTS to capture the assessment surfaces from the browser suite.

## Phase 3F history and memory

Learning-progress Chromium cases exercise browser pagination and cleanup recovery. Set PROGRESS_SCREENSHOTS to an output directory to capture the running screens.

Phase 3 verification on the PR #24 baseline uses the [current regression evidence](PHASE_3M_REPORT.md).
