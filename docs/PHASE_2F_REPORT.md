# Phase 2F implementation report

## Repository and scope

Phase 2E was merged through GitHub PR #8. Phase 2F uses the independent project repository and the complete application tree at `d7152d951d70ae2531fe0f06de6b3252e7618959` (the verified successor to `ee8510d`). The branch is `feature/phase-2f-classroom-engine-integration`, with `main` as the draft PR base. Production classroom HTTP, web workflows, identity integration and Phase 3 work remain pending separate authorization.

## What changed

- `classroom/application.py` consolidates trusted owner-scoped operations and projections. `classroom/runtime.py` owns composition and single-worker admission. `classroom/observability.py` times safe categories for application and graph stages.
- `classroom/storage/{assessment,contracts,service}.py` adds bounded history and checkpoint-to-published-quiz verification. `classroom/workflow/{engine,graph}.py` supports trusted checkpoint verification at grading and completion stages and adds per-agent timings. `.gitignore` covers the SQLite worker lock.
- `experiments/evaluate_classroom.py` contains reference cases and opt-in bounded Gemini evaluation. `experiments/classroom_demo.py` runs the actual application with persistent SQLite and a synthetic learner. Both tools require a configured key for live execution.
- `tests/test_application.py` and `tests/test_evaluation.py` extend regression coverage without adding a production simulated provider. No dependency, migration, frontend or OpenAPI contract changes were required.
- README, architecture, database, security, testing, API, roadmap and task documentation record the Phase 2F boundary. The [engine guide](CLASSROOM_ENGINE_GUIDE.md) includes the lifecycle diagram and PowerShell demo, and the [evaluation guide](EDUCATIONAL_EVALUATION.md) provides fixtures, budgets and an independent review rubric.

The [engine guide](CLASSROOM_ENGINE_GUIDE.md) describes preservation of a committed score when a checkpoint is damaged. SQLite admission assumes one canonical path on a local filesystem. PostgreSQL admission assumes session-level connections and does not fence an old worker if its guard connection fails. Application callers must drain or cancel outstanding jobs before closing the context. Provider execution can repeat after partial failures or restarts. No score is treated as proof of mastery.

## Verification

| Check | Actual result |
| --- | --- |
| Pre-change locked backend suite | 159 passed, 0 failed, 0 skipped in 114.71 seconds. SQLite and local PostgreSQL 18.7 were enabled. |
| Locked setup and Ruff | `uv sync --locked`, Ruff lint and Ruff format checks passed on Windows with Python 3.12.14. |
| Final locked backend suite | 172 passed, 0 failed, 0 skipped in 188.64 seconds. SQLite and local PostgreSQL 18.7 were enabled. |
| Migrations and schema drift | Alembic upgrade, repeat upgrade and schema drift verification on isolated SQLite and PostgreSQL databases are covered in the final suite. |
| Recovery and independent sessions | The suite covers actual subprocess restart with preserved checkpoint and accepted state, parallel branches, separate database transactions, clear-memory and cleanup faults, replay, conflicting submissions, feedback failure, learner isolation and unusable checkpoints. |
| Two-lesson cases | The existing adaptive integration tests cover first lesson, relevant recall, successful and unsuccessful retest, and unrelated memory exclusion on both databases. |
| Educational reference command | Eight reference cases, structural retest freshness, and unrelated memory exclusion checked offline. No educational accuracy rates were inferred. |
| Live Gemini evaluation and persistent interactive demo | Both commands exited 1 with the configuration message. No Gemini key was available. Zero live dispatches, model availability checks, token measurements or latency measurements. |
| API and web regression | OpenAPI and TypeScript contract regenerated with no tracked diff. Frontend ESLint, TypeScript and production build passed (Next.js 16.4.6). |
| Publication hygiene | 65 relative Markdown links across 22 documents resolved. The staged whitespace check and tracked secret-pattern and restricted-path checks passed. |

Backend commands include `uv run --locked pytest -ra` with `TEST_POSTGRES_DSN` set to the disposable PostgreSQL server, `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, and `uv run --locked python -m experiments.export_openapi`. The tests exercise Alembic migrations and drift on each backend. From `apps/web`, verification ran `npm.cmd run generate:api`, `npm.cmd run lint`, `npm.cmd run typecheck` and `npm.cmd run build`. Provider behavior elsewhere in the suite uses test doubles. Their results and suite duration are not provider performance measurements.

## Exit assessment

- Implementation and applicable automated verification are complete for the scoped internal engine with all applicable automated tests passed. Tests verify structural behavior, persistence and fault boundaries.
- Live Gemini verification and live demonstration remain blocked by credential configuration. Configure a real available model, run the opt-in harness and interactive demonstration, and retain only synthetic artifacts for review.
- Independent educational quality and implementation review are pending. Formal Phase 2 acceptance stays open.
- Multi-worker operations and student enrollment require authenticated identity, durable jobs with fencing, quotas, erasure and privacy controls, safe rendering and independent review. The Phase 3 application contract is documented. Phase 3 has not started.
- GitHub publication, draft PR review and remote CI require GitHub authentication. GitHub CLI authentication in this sandbox returned HTTP 401: Bad credentials. No branch was published and remote CI has not run for Phase 2F.
