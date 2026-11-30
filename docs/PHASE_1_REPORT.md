# Phase 1 implementation report

**Date** — 30 November 2026

**Status** — Local stabilization verified. Live Gemini, publication and hosted CI remain open.

## Completed work

- Initialized an independent Git repository at `outputs` on `main`. The parent repository was outside the project and was left untouched. Kept `AGENTS.md` and `README.md` at the project root and preserved the original documentation.
- Added a FastAPI app with two liveness routes, environment settings, CORS allowlisting, JSON request logs and redacted errors. Committed the generated OpenAPI contract as frontend input.
- Added a Next.js App Router landing page, Tailwind and shadcn/ui component configuration, generated API types and a server-side, no-cache health probe. The page reports backend state from the actual response.
- Initialized a business Alembic revision and separated the experimental LangGraph checkpoints from runtime API modules. Verified a fixed sequence, actual branch overlap, a join, interruption and cross-process resume on each database.
- Added an opt-in Gemini experiment for configurable async text and JSON generation, Pydantic validation, usage reporting and redacted errors.
- Added uv and npm lockfiles, environment examples, ignore rules, PowerShell setup instructions and a GitHub Actions verification workflow with a disposable PostgreSQL service.

## Created and modified files

- **Repository root** — Added `.gitignore`, `.gitattributes` and `.github/workflows/foundation.yml`. Updated `README.md`. Kept `AGENTS.md`.
- **Backend** — Added `apps/api`, including runtime modules, backend env template, Python version, uv manifest and lock, OpenAPI snapshot, migration files, experiments and tests.
- **Frontend** — Added `apps/web`, including env template, npm manifest and lock, component and build configuration, TypeScript, CSS, page, health client and generated API types.
- **Design docs** — Updated `ARCHITECTURE.md`, `TECH_STACK.md`, `ROADMAP.md` and `TASKS.md`. Added this report and kept the other original documents.

## Initial dependency resolution

Tested with Python **3.12.14**, its SQLite **3.53.1**, uv **0.12.21**, Node **24.15.0**, npm **11.12.1** and PostgreSQL **18.7**. Lockfiles contain all transitive versions.

| Backend direct dependency | Version |
| --- | --- |
| aiosqlite | 0.22.1 |
| Alembic | 1.20.1 |
| FastAPI | 0.165.0 |
| Google Gen AI | 3.6.1 |
| LangGraph | 1.2.24 |
| LangGraph PostgreSQL checkpointer | 3.2.1 |
| LangGraph SQLite checkpointer | 3.1.3 |
| psycopg with binary extra | 3.3.9 |
| Pydantic | 2.14.4 |
| Pydantic Settings | 2.16.3 |
| SQLAlchemy with asyncio extra | 2.1.9 |
| Uvicorn | 0.55.0 |
| HTTPX | 0.29.0 |
| pytest | 9.2.0 |
| Ruff | 0.17.6 |

| Frontend direct dependency | Version |
| --- | --- |
| Next.js and ESLint config | 16.4.6 |
| React and React DOM | 19.3.0 |
| Tailwind and Tailwind PostCSS | 4.3.3 |
| TypeScript | 5.9.3 |
| ESLint | 9.39.5 |
| openapi-typescript | 7.13.0 |
| clsx | 2.1.1 |
| tailwind-merge | 3.7.1 |
| Node type declarations | 24.19.4 |
| React type declarations | 19.3.3 |
| React DOM type declarations | 19.3.0 |

## Decisions and compatibility findings

- TypeScript 5.9.3 satisfies the OpenAPI generator peer contract. npm rejected the initial TypeScript 6.0.3 graph, so no force or legacy peer flags are required.
- SQLAlchemy's asyncio extra brings in greenlet. Windows PostgreSQL experiments and migrations use a selector event loop through a scoped runner because async psycopg rejected the default Windows proactor loop.
- The Alembic revision establishes migration bookkeeping. The domain schema starts when domain rules are implemented.
- The landing page uses the requested shadcn/ui foundation with a centered layout. Astryx template discovery and scaffolding ran in a scratch directory and informed the layout, with no added runtime UI stack.

## Commands and observed results

| Command or check | Result |
| --- | --- |
| `git init -b main outputs`, `git -C outputs rev-parse --show-toplevel` | Independent root verified. |
| `uv python install 3.12`, `uv sync`, `uv sync --locked` | Python runtime downloaded. The sandbox denied creation of the managed minor-version alias, and uv found the extracted 3.12.14 runtime directly. Locked environment installed. |
| `uv run --locked ruff check .`, `uv run --locked ruff format --check .` | Passed. |
| `uv run --locked alembic upgrade head`, `uv run --locked alembic current` | Local SQLite reached `0001_foundation (head)`. |
| `uv run --locked pytest -ra`, with `TEST_POSTGRES_DSN` set | **9 passed in 26.03 seconds**. Five HTTP tests, two migration tests and two graph restart tests. Both migrations were rerun to check idempotence. |
| Local PostgreSQL `initdb` and `pg_ctl` | Started an isolated 18.7 server on loopback. The test started and resumed a thread in separate Python processes against the real server. The server was stopped after tests. |
| `uv run --locked python -m experiments.export_openapi`, `npm.cmd run generate:api` | OpenAPI and TypeScript contract generation succeeded. |
| `npm.cmd install`, `npm.cmd ci` | Resolved and installed from the committed lock without forced peer resolution. |
| `npm.cmd run lint`, `npm.cmd run typecheck`, `npm.cmd run build` | Passed. Next.js built the dynamic landing page. |
| Local production HTTP smoke | Both FastAPI health routes returned 200. Next.js displayed **Unavailable** before API startup and **Connected** once the API was running. |
| `git check-ignore` and credential-pattern scan | Real env paths, local databases, virtualenv and build dependencies were ignored. Both env templates were includable. No Google API key, Supabase secret key or PEM private key patterns were found in nonignored files. |
| `uv run --locked python -m experiments.gemini_smoke` | Exited with a missing-key message before sending a provider request. Live calls, content and usage are unverified. |

## Initial verification notes

- Docker Desktop's Linux daemon was unavailable locally. PostgreSQL verification used a disposable native Windows instance. The GitHub Actions workflow was authored and its component checks ran locally. A hosted CI run remains pending.
- The initial ESLint 9.39.5 line was unsupported. The stabilization described below supersedes it.
- Configure a Gemini key in an ignored `apps/api/.env` or as a process variable. From `apps/api`, run `uv run --locked python -m experiments.gemini_smoke` to close the provider gate. See [README](../README.md).
- The local API, web, database and orchestration foundation passed verification. Phase 2 readiness is conditional on closing the live Gemini gate. Phase 2 has not started.


## Final verification and stabilization

### Repository and publication

Git inspection identified an independent project root at `outputs`. Before GitHub was connected, the initialized repository used `main`, so the initial Phase 1 commit `14169f3` was created there. Publication preparation preserved that commit at `feature/phase-1-foundation` and prepared the documentation-only `main` commit `ffd1b48` above the GitHub `LICENSE` commit `ec94e3b`. The audit fetched GitHub again and found local `main` one commit ahead, with the unchanged license. The stabilization branch is based on `ffd1b48`, with the Phase 1 files restored from the preserved foundation branch. The original commit and both main histories are preserved.

Publication requires approval and authenticated write access. The intended targets are the documentation commit on `main` and the reviewed implementation on `feature/phase-1-stabilization` for a pull request. Hosted GitHub Actions cannot run this workflow until the implementation branch is published. Phase 1 is awaiting review, and Phase 2 has not started.

### Review fixes

- Require an async database dialect and a nonblank Gemini model in validated settings. Suppress configuration input values in validation messages.
- Keep CORS headers on redacted 500 responses and verify this through the API tests.
- Enable SQLite foreign-key enforcement for Alembic connections. Close connections and dispose the migration engine on success and error. PostgreSQL uses the Windows selector event loop and a disposable test database.
- Validate Gemini JSON without unexpected properties, require total token usage from both calls, and print only sanitized error categories or provider status.
- Retain independent-process checkpoint tests on both databases. The phase remains a single-run feasibility experiment. Production worker lease and fencing coverage belongs with production workers.
- Leave the frontend probe server-side with a request deadline, response shape validation, redirects disabled and caching disabled.

### Dependency and security results

- ESLint **10.15.0** replaces 9.39.5. Next.js runtime stays **16.4.6**. Its bundled lint preset has incompatible import, JSX accessibility and general React plugins, so the config directly uses the Next.js **16.4.6** plugin, React Hooks **7.1.1**, and typescript-eslint **8.74.0**. The standalone config retains Next Core Web Vitals, Hooks and TypeScript rules. The removed preset rules are outside the current automated lint coverage. Strict peer resolution and `npm ls eslint --all` passed. [ESLint support](https://eslint.org/version-support/) · [Next.js standalone plugin](https://nextjs.org/docs/app/api-reference/config/eslint).
- `npm audit` reported **0** known vulnerabilities on the updated lock. `uv audit --locked --python-version 3.12` with Windows and Linux targets found **0** known vulnerabilities and no adverse project statuses in **73 packages per target**. The Python lock is unchanged.
- Publication checks cover the entire staged tree and the diff from the fetched GitHub branch. Only empty credential fields appear in the environment examples. The original PDF, actual environment files, private data, local databases and generated dependency folders are excluded.

### Observed results

| Check | Result |
| --- | --- |
| `uv sync --locked`, Ruff check and format check | Passed |
| `uv run --locked pytest -ra` | **13 passed in 106.18 seconds**. Includes both database migrations, SQLite and real PostgreSQL 18.7 cross-process restart tests, health/error/CORS cases, and settings validation. |
| Alembic CLI | SQLite at `0001_foundation (head)`. |
| OpenAPI and TypeScript generation | Passed |
| ESLint, TypeScript and Next.js production build | Passed |
| Production HTTP smoke | Both health routes returned 200. The built frontend correctly changed from Unavailable to Connected after the API started. |
| `uv run --locked python -m experiments.gemini_smoke` | Exited **1** with a missing-key message. No provider request was made. Authentication, model access, text and JSON responses, response validation, usage, and live API errors remain unverified. |
| Hosted CI | Pending publication. The fetched GitHub branch contains the existing license and has no foundation workflow. |

Phase 2 readiness requires a passing live Gemini smoke test, implementation review, and hosted CI after the approved push.
