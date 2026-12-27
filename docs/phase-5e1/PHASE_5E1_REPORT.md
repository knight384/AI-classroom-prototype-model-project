# Phase 5 E1 · Implementation evidence

Verified clean outputs checkout on feature/phase-5-ui-ux-excellence at f0fb00dae1aa2f8667b26d9849494a41ed7cc036, PR #34 merge parents 74db25d and edb519c. Local main and origin/main matched HEAD. Branch one ahead of its own tracking ref. GitHub push lookup for that SHA confirmed [Foundation 52110879531](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/52110879531) completed successfully. Read-only DeepTutor main clean at 37d9d984683e014a17c01751baf391dbe2933eec.

Implemented only apps/api/experiments/retrieval and tests/test_retrieval_e1.py. Independent contracts, synthetic fixtures, deterministic scorer, CLI and schema. No production code, database schema, authentication, workers, generated contracts, frontend or dependencies changed. No upstream imports.

## Local checks

Windows Python 3.12.14, existing .venv. All final rows exit 0. Times are pytest summary durations or observed command durations, not retrieval latency. Runs overlap in coverage.

| Check from apps/api | Result |
|---|---|
| python -m pytest -q tests/test_retrieval_e1.py | 22 passed in 1.30s |
| python -m pytest -q -ra --tb=short tests/test_study_documents.py tests/test_study_office.py tests/test_tutor_jobs.py tests/test_evaluation.py | 16 passed in 63.76s |
| python -m pytest -q -ra --tb=short | 307 passed, 0 skipped, 0 failed in 947.46s including E1. Separate loopback disposable PostgreSQL and temporary SQLite. Server stopped |
| python -m experiments.retrieval twice | Identical JSON in 5.563s and 4.873s. See 05 for scripted diagnostics |
| ruff check . and ruff format --check . | Clean in 0.637s and 0.570s, 165 formatted files |
| Compare sorted create_app().openapi() to openapi.json and generate Case and Report schemas | Matched in 15.87s. No separate backend type checker configured |
| openapi-typescript 7.13.0 to disposable path | Generated in 4.1s, matched checked-in TypeScript after newline normalization. Existing staged web toolchain with matching normalized package lock |
| uv lock --check --offline and uv sync --check --locked --offline | Resolution 77 packages in 6ms, sync resolved in 4ms and checked 75 in 39ms, no changes |

Initial focused run 21 passed and one failed. Same-owner withdrawal was masked by selection filtering. Corrected precedence after checking ownership. Fixed Ruff default and formatting issues. Clarified synthetic fixture text and reran focused tests and CLI independently during full regression. Sandbox uv cache writes failed, host offline checks succeeded. Corrected an escaping error in the in-memory contract check and normalized Windows line endings for the staged lock comparison.

Browser suites left to hosted CI because no shared runtime or contract changed. No claim of measured production retrieval quality. No external calls from evaluator, E2 execution, deployment or release. Preserve one graph worker per database, durable checkpoints, existing grading, source fencing, memory and FSRS. DV01–DV14 remain open. Production and real pilot NO-GO. Video deferred, podcast and OCR pending. Leave uncommitted for review.
