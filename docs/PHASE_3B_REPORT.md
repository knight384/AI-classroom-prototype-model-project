# Phase 3B implementation report

## Scope and base

Phase 3B started from the complete Phase 3A commit `5fa60b71e23cdb2b91e2239f03bfc829020dbd04`. During implementation, PR #10 merged Phase 3A. The verified merge has the same project tree, and the Phase 3B branch was advanced to `f4ea8de`. The draft PR base is `main` and the feature branch is `feature/phase-3b-background-jobs`.

The implementation adds typed commands, a business job and idempotency repository, fenced storage effects, a standalone worker and operational settings. It reuses existing graph execution, reconciliation, scoring, memory and Gemini integration. Revision `0004_background_jobs` follows `0003_learner_status` and adds two tables with composite ownership constraints and queue indexes. Existing classroom and authentication HTTP contracts are unaffected. See the [worker operations guide](WORKER_OPERATIONS_GUIDE.md) for architecture diagrams, retry rules, crash boundaries and exact PowerShell setup.

## Verification

| Check | Result |
| --- | --- |
| Pre-change backend baseline | 188 passed, 0 failed, 0 skipped in 215.15 seconds against SQLite and PostgreSQL 18.7. |
| Final backend and integration | 205 passed, 0 failed, 0 skipped in 227.60 seconds against SQLite and PostgreSQL 18.7. The run included 17 new job and worker cases, migrations, schema drift and actual subprocess recovery. |
| Dependency and lint | `uv sync --locked` passed. Ruff lint and formatting passed. No new dependency was introduced. |
| API contract and documentation | OpenAPI regenerated without changes. Credential-pattern, restricted-path and staged whitespace checks passed. Verified 81 relative links across 26 documents. |
| Worker CLI | Fresh SQLite migration and schema drift check passed. Separate checkpoint initialization succeeded. Worker startup reported gemini_configuration_required with exit 1 because there was no key. |
| Web | A fresh Windows copy passed strict npm ci, ESLint, TypeScript and production build. Chromium passed 6 tests, with 0 failed or skipped, in 10.6 seconds. In-place npm ci still hits EPERM on the existing Next.js native module. The clean-copy result verifies the lockfile. |
| Live Gemini and Supabase | Deferred. No successful live requests were made in this milestone. |
| GitHub publication | GitHub CLI returned HTTP 401: Bad credentials in the sandbox. The feature branch remains local and remote CI has not run for this commit. |

Backend cases cover transaction rollback, concurrent idempotency, real process claim competition and lease recovery, stale-generation write rejection, cleanup retries, cancellation, committed-effect reconciliation, authorization and epoch checks. Existing graph tests cover checkpoint recovery and adaptive lesson processing. The worker logs durable job metadata only.

## Exit boundary

Phase 3C can consume command receipts and owner-scoped job status after review and separate authorization. It still must implement HTTP ownership dependencies, transport-specific idempotency rules, opaque assessment gates, rate limits and the authenticated classroom endpoints. Do not start more than one graph worker per business database. PostgreSQL admission loss is detected and work is cancelled, with a potential window before detection and no distributed checkpoint fence. Provider execution remains at-least-once. Account erasure, student enrollment, live provider verification and independent educational and implementation reviews remain open.
