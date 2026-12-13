# Multi-Agent Adaptive AI Classroom

An authenticated adaptive classroom with private study materials, source-grounded tutoring, flashcards, study planning and timed mock examinations. The initial reviewed topic catalogue covers electrical circuits. Use synthetic learners while the release gates remain open. [Learner workspace guide](docs/COMPLETE_APPLICATION_GUIDE.md) · [Execution status](docs/PHASE_3_EXECUTION_STATUS.md)

Official repository: [Multi-Agent Adaptive AI Classroom](https://github.com/knight384/AI-classroom-prototype-model-project).

Use a feature branch and a pull request for implementation changes. See the [Phase 1 report](docs/PHASE_1_REPORT.md) for the current review and provider gates.

## Windows PowerShell setup

Use Git, uv and Node.js 24 with npm 11. Commands start from the repository root. Check your location with `git rev-parse --show-toplevel`.

```powershell
uv python install 3.12
Push-Location apps/api
uv sync --locked
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
uv run --locked alembic upgrade head
Pop-Location

Push-Location apps/web
npm.cmd ci --strict-peer-deps
if (-not (Test-Path .env.local)) { Copy-Item .env.example .env.local }
Pop-Location
```

The migration creates the local SQLite data directory and applies the business schema through the current Alembic head. Runtime startup does not apply migrations. Relative SQLite paths resolve from the API working directory. To use PostgreSQL for the business migration, provision a database first and set `DATABASE_URL` to a `postgresql+psycopg://` connection URL. Keep credentials in the local environment or an ignored env file.

## Start the apps

Backend terminal, from project root:

```powershell
Set-Location apps/api
uv run --locked python -m classroom
```

The backend listens on loopback, port 8000 by default. Try `Invoke-RestMethod http://127.0.0.1:8000/api/v1/health`. Both health routes report HTTP service liveness. Set `BACKEND_PORT` in the API env file and update the frontend URL if you change the port.

Frontend terminal, from project root:

```powershell
Set-Location apps/web
npm.cmd run dev
```

Open [localhost:3000](http://localhost:3000). The Next.js server checks the configured FastAPI URL on each page request. Refresh the page after starting or stopping the backend. The web uses `BACKEND_API_URL` server-side. Neither service requires a Gemini or Supabase credential to start.

## Verify

```powershell
Push-Location apps/api
uv audit --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -ra
uv run --locked python -m experiments.export_openapi
Pop-Location
Push-Location apps/web
npm.cmd audit
npm.cmd run generate:api
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build
Pop-Location
```

The SQLite graph test uses two Python processes with the same thread ID and checkpoint file. To also run PostgreSQL checkpoint and migration tests, set `TEST_POSTGRES_DSN` in your terminal to a **dedicated disposable test database** with schema setup permissions. Use the psycopg DSN format `postgresql://USER:PASSWORD@HOST:5432/DATABASE`. Then run `uv run --locked pytest -m postgres -ra` from `apps/api`. The test creates LangGraph checkpoint tables if needed and removes its own thread. The business migration uses a separate Alembic revision operation.

From `apps/api`, set `GEMINI_API_KEY` through the environment or ignored `.env`, optionally set `GEMINI_MODEL`, and run `uv run --locked python -m experiments.gemini_smoke`. This makes two live generation calls using synthetic circuit prompts and reports usage when the provider returns it. Check plan costs and quota before running. Without a key the script exits before sending a request.

## Phase 2A provider

The backend provider package exposes typed, asynchronous text and structured generation. The Gemini smoke script uses that same package and synthetic educational input. Set `GEMINI_API_KEY` only in the API process environment or ignored `apps/api/.env`. The safe template documents model, output, timeout, retry and concurrency settings.

The owner approved starting Phase 2A while live Gemini, remaining independent review and final Phase 1 CI acceptance are deferred. The observed GitHub Actions runs passed. Formal acceptance and live verification remain open. See the [Phase 2A report](docs/PHASE_2A_REPORT.md).

## Phase 2B classroom agents

The local backend now provides four independent classroom agents, typed private and learner quiz models, and deterministic assessment. The agents consume the Phase 2A provider interface. See the [Phase 2B report](docs/PHASE_2B_REPORT.md) for invocation contracts, validation rules and verification. The owner approved Phase 2B development with live Gemini and remaining review gates deferred.

## Phase 2C classroom workflow

The backend now includes an async classroom engine with a fixed LangGraph topology, parallel quiz and doubt generation, a learner-safe pause, and checkpoint-backed resume. Inject the four agents and a saver using the interfaces in the [Phase 2C report](docs/PHASE_2C_REPORT.md). The existing backend HTTP surface remains the health endpoints. Verify with the full backend suite against SQLite and a disposable PostgreSQL database.

## Phase 2D business storage

The internal classroom service persists reviewed topics, owner-scoped lessons, immutable questions, accepted submissions, deterministic assessments and tentative learner observations. Open the business database and the checkpoint saver separately. See the [Phase 2D report](docs/PHASE_2D_REPORT.md) for usage, entity relationships and recovery boundaries.

## Phase 2E adaptive lessons

The internal `AdaptiveClassroom` entry point selects a topic from a small reviewed synthetic physics catalog. Register the catalog explicitly with `install_catalog()`, then start an owned lesson by topic ID. The service ranks at most three current evidence-linked observations and binds at most one fresh retest. The [Phase 2E report](docs/PHASE_2E_REPORT.md) documents the selection policy, result flags and verification.

## Project documents

| Document | Purpose |
| --- | --- |
| [AGENTS](AGENTS.md) | Persistent implementation rules |
| [Phase 1 report](docs/PHASE_1_REPORT.md) | Executed checks, versions and remaining gates |
| [PDF analysis](docs/PDF_ANALYSIS.md) | Reference behavior, source walkthrough and risks |
| [PRD](docs/PRD.md) | MVP scope and acceptance criteria |
| [Architecture](docs/ARCHITECTURE.md) | Boundaries, workflow and recovery |
| [Stack](docs/TECH_STACK.md) | Version evidence and integration gates |
| [Database](docs/DATABASE.md) | Ownership, constraints and retention |
| [API](docs/API_SPEC.md) | HTTP contracts and state transitions |
| [UI/UX](docs/UI_UX.md) | Student journey and interaction states |
| [Roadmap](docs/ROADMAP.md) | Implementation phases and exit gates |
| [Tasks](docs/TASKS.md) | Ordered backlog |
| [Testing](docs/TESTING.md) | Verification strategy |
| [Security](docs/SECURITY.md) | Trust boundaries and pilot gates |


## Phase 2F classroom engine

The trusted Python application service connects adaptive lessons, durable assessment, results, history and memory. The developer-only Gemini demonstration uses persistent SQLite. See the [classroom engine guide](docs/CLASSROOM_ENGINE_GUIDE.md), [educational evaluation](docs/EDUCATIONAL_EVALUATION.md) and [Phase 2F report](docs/PHASE_2F_REPORT.md).


## Phase 3A authentication

Phase 3A adds synthetic Supabase authentication, a protected account page and an owner-scoped current learner endpoint. See [local setup](docs/SUPABASE_AUTH_SETUP.md) and the [Phase 3A report](docs/PHASE_3A_REPORT.md).


## Phase 3B durable jobs

Phase 3B adds a dedicated database-backed classroom worker. See the [worker operations guide](docs/WORKER_OPERATIONS_GUIDE.md) for PowerShell bootstrap and the [phase report](docs/PHASE_3B_REPORT.md) for current verification.


## Phase 3C classroom API

Phase 3C serves the authenticated classroom contract and a same-origin frontend gateway. See the [Classroom API guide](docs/CLASSROOM_API_GUIDE.md) and [verification report](docs/PHASE_3C_REPORT.md).


## Phase 3D classroom workspace

The protected workspace is available at /dashboard and /classroom. See the [design system](docs/DESIGN_SYSTEM.md) and [Phase 3D report](docs/PHASE_3D_REPORT.md).

## Phase 3E assessment experience

Phase 3E adds interactive assessment and detailed feedback on /classroom/{id}. See the [Phase 3E report](docs/PHASE_3E_REPORT.md) for the submission flow, screenshots and verification.

## Phase 3F history and memory

Protected History and Memory show owned lesson activity and support confirmed learning-memory clearing. See the [Phase 3F report](docs/PHASE_3F_REPORT.md).

## Visual learning

The protected workspace offers reviewed diagrams and private source-bound visuals. See the [visual learning guide](docs/VISUAL_LEARNING_GUIDE.md) and [future feature expansion](docs/FUTURE_FEATURE_EXPANSION.md).

Phase 3 verification on the PR #24 baseline uses the [current release assessment](docs/PHASE_3_FINAL_REPORT.md).

## Phase 4 readiness

Production and real pilot admission are blocked. [Execution tracker](docs/PHASE_4_EXECUTION_STATUS.md) · [Release decision](docs/PHASE_4_FINAL_REPORT.md)
