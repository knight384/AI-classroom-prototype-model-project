# Phase 4A · Security and recovery evidence

The initial Windows retest used Python 3.12.14 and the original 90-second checkpoint and 15-second extraction deadlines. Run from apps/api with `python -m pytest -q tests/test_checkpoint.py::test_sqlite_restarts_between_start_and_resume "tests/test_study_documents.py::test_private_study_intake[sqlite]" --durations=4`. Two passed, zero failures or skips, 101.82 s, exit 0. Checkpoint test call 42.99 s, document test call 26.53 s plus setup 16.14 s. The document test performs multiple operations. Its total cannot identify an individual subprocess duration. Previous Windows origin remains unresolved. [Historical traces](PHASE_3M_REPORT.md)

## Recovery matrix

| Boundary | Evidence to inspect | Residual risk |
|---|---|---|
| Accepted before claim, retry or expired lease | test_jobs.py, independent database transactions and stale generation checks | External work may execute again |
| Document extraction and deletion before publish | test_study_documents.py, owner and lease validation | Slow subprocess and host stalls |
| Tutor, note and visual generation | test_tutor_jobs.py, test_note_jobs.py and test_visual_jobs.py | Verify every resource against account erasure once policy exists |
| Card generation and memory withdrawal | test_flashcard_generation.py and signed classroom scenario | Separate source deletion from learner-authored content |
| Lost assessment acknowledgment and duplicate attempts | assessment.spec.ts, classroom.spec.ts and test_mock_exams.py | Preserve closed snapshots and score receipts |
| Checkpoint restart and rollback | test_checkpoint.py and test_classroom_workflow.py, fresh thread per case | Multiple graph writers remain unsupported |

For a trusted disposable environment, set CHECKPOINT_WRITER_PYTHON to the absolute previous locked interpreter and use the candidate interpreter to run `-m pytest tests/test_classroom_workflow.py -k classroom_restart` with TEST_POSTGRES_DSN pointing to the disposable cluster. Reverse interpreters to test rollback. Require unchanged lesson identity, three correct answers and zero observations after restart. No business schema change is planned. Backup restoration, account erasure and degraded queue readiness remain open.

## Local candidate e0f32f7 · 2026-12-13

| Windows check | Result |
|---|---|
| Python 3.12.14 candidate installation and repeat offline locked sync | Clean environment installed 75 packages. Repeat sync and uv pip check exit 0 |
| Backend, SQLite and disposable PostgreSQL 18.7 | 259 passed, 0 failed, 0 skipped, 1605.58 s, exit 0 |
| Paused classroom baseline writer to candidate reader | 2 passed, 17 deselected, 61.82 s, exit 0 |
| Paused classroom candidate writer to baseline reader | 2 passed, 17 deselected, 106.93 s, exit 0 |
| Ruff lint and formatting, lock check, OpenAPI and generated TypeScript comparison | Passed. Regenerated TypeScript matched ignoring line endings, exit 0 |
| ESLint, TypeScript, Next.js 16.4.6 production build | Each exited 0 |
| Standalone Chromium, one worker | 24 passed, 0 failed or skipped, 3.8 min, exit 0 |

Both directions exercised both engines with distinct processes and preserved lesson identity, score 3/3 and zero observations without provider regeneration. The disposable PostgreSQL quiz service ran 17:04:44–17:08:20 IST before the repository environment changed at 17:09:39. Basic checkpoint experiments also resumed in both directions. These synthetic checkpoints do not prove historical backup restoration. No schema change. The frontend staging copy matched all tracked web files after line ending normalization. Signed test sessions use synthetic services. No test deadlines changed.

The original subprocess stalls did not recur in the full backend run. There is no established root cause. Host CIM resource counters were inaccessible. Complete per-process utilization, failure-time DB health and traces remain unavailable. Preserve the previous failures. Capture start, ready, exit and queue timestamps on recurrence before proposing deadline changes.

Integrated Chromium started its disposable environment at 17:17:58 IST after standalone teardown. All 14 scenarios passed in 5.5 min, zero failed or skipped, exit 0. One Playwright worker, local gateway, test API and synthetic provider. Includes memory clearing, interrupted setup isolation and authoritative exam submission. No live service evidence.

[Cold restore drill](DISASTER_RECOVERY_GUIDE.md) passed both engines. Phase 3 at 21fee01 and 43fc169 have identical migrations through 0023_mock_exam_attempts. Fresh migration to that revision then upgrade to head is a no-op at the schema boundary. Both Alembic checks detected no new operations before graph initialization. Restored ownership, epochs 1 and 0, accepted quiz replay, paused graph resume to 3/3, expired generation fencing, pending second learner job and withdrawal of a private document and its original were asserted. Full derived-resource erasure after historic backup restoration remains open.

## Queue and database faults after PR #26

Windows Python 3.12.14 with disposable PostgreSQL 18.7 and SQLite. From apps/api with TEST_POSTGRES_DSN pointing only at the new test cluster, python -m pytest -q --tb=short tests/test_classroom_api.py tests/test_jobs.py tests/test_migration.py passed 31, zero failed or skipped in 136.01 s, exit 0. Includes simulated unclaimed overdue work through the signed API, queue recovery on claim, unavailable SQLite path with HTTP liveness, PostgreSQL worker lock disconnect, process interruption after claim and extraction, stale writes, duplicate receipt recovery, worker shutdown, provider timeout and rate limit with two attempts, and one-command owner saturation. No real provider or distributed fencing. [Signal interpretation](PRODUCTION_DEPLOYMENT_GUIDE.md)

## Full post-merge local regression · 2026-12-13

Tested application f0369d2 and generated types on Windows with the locked Python environment and a disposable PostgreSQL cluster. Opt-in drill c89ac1e ran separately on independent stores. The staged frontend matched every tracked web file ignoring line endings. Synthetic providers only. No changes to deadlines. Counts below are separate runs, never additive with focused tests.

| Invocation | Result | Duration | Exit |
|---|---|---:|---:|
| python -m pytest -q --tb=short | 264 passed | 415.53 s | 0 |
| npm run lint | Passed | 31.68 s | 0 |
| npm run typecheck | Passed | 16.19 s | 0 |
| npm run build | Passed | 26.35 s | 0 |
| Playwright test --config playwright.config.ts --workers 1 | 24 passed | 1.7 min | 0 |
| Playwright test --config playwright.integration.config.ts --workers 1 | 14 passed | 2.3 min | 0 |

Zero reported failures or skips in each completed suite. Backend ran before browser tests. Frontend static verification overlapped backend work. Local logs outside Git under sibling work directory include p4-focused.log, p4-full.log, p4-dr5.log, pr26-standalone.log and pr26-integration.log. Ruff check and format check (155 files), experiments.export_openapi, openapi-typescript 7.13.0 comparison and static staging topology passed, exit 0. Git diff whitespace, relative Markdown files, selected credential patterns and restricted extensions checked across 15 paths. No findings. No independent security certification. GitHub CLI authentication failed locally. PR #26 checks predate these changes.

## Post-merge CI and runtime checks

Reviewed the official [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1), [setup-node v7.2.0](https://github.com/actions/setup-node/releases/tag/v7.2.0) and [setup-uv v10.4.2](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) manifests against release commits. All declare node24. Use a hosted runner supporting at least 2.327.1. Authenticated Git from container actions needs 2.329.0 and is unused. Pin each full commit, disable persisted checkout credentials and uv cache, retain contents read, no repository secrets, locked uv 0.12.21, Python 3.12, Node 24.15.0 and npm ci. Hosted push and PR evidence remains external.

An isolated offline Windows sync with --locked --no-dev --no-editable exited 0. The new CI check found FastAPI and packaged timezones without pytest or Ruff. An initial web classification failed because npm marks the optional Next Playwright peer devOptional. The corrected lock check distinguishes mandatory dependencies from optional peers. Both topology checks and runtime check exited 0. Docker Desktop denied pipe access, image scanners were unavailable, and existing tags cannot establish historical base digests. Preserve the verified recipes until reviewed platform manifest digests, SBOM, scan and rebuild evidence are available. Do not promote mutable tags.

## Candidate digest review

The follow-up pins staging API, uv, both Node stages and the CI PostgreSQL service using official GHCR and Docker Hub manifest indexes. The downloaded bytes matched each registry Docker-Content-Digest header by SHA-256 and contained linux/amd64 and linux/arm64. These are candidate inputs only. No Docker rebuild, signature verification, image scan or historical digest equivalence is asserted. Review each future refresh, scan the rebuilt layers and repeat the affected integration path before promotion. The separate historical drill PostgreSQL 18.7-bookworm tag remains as originally verified. Its observed index was sha256:e742a2668255221388004f3a42b6150a2103f5054ab3a4a93ae9e4f01e551c35. The recovery controller still builds the earlier Git snapshots. Do not treat it as a test of these newer application recipes.
The trust-authenticated CI database now publishes only on runner loopback. A local YAML parse checked that binding, the three forty-character pins, contents read and disabled credential persistence. Hosted job execution remains required.
