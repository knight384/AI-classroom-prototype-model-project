# Local development setup

From the repository root on Windows, use Python 3.12 through uv and Node 24 with npm 11. Create local environment files only when absent. The backend and web examples document their separate settings.

```powershell
Push-Location apps/api
uv sync --locked
if (!(Test-Path .env)) { Copy-Item .env.example .env }
uv run --locked alembic upgrade head
Pop-Location
Push-Location apps/web
npm.cmd ci --strict-peer-deps
if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
Pop-Location
```

For an authorized configured classroom, initialize checkpoints with `uv run --locked python -m classroom.worker --init-checkpoints` from apps/api. Run the API with `uv run --locked python -m classroom` and exactly one worker with `uv run --locked python -m classroom.worker` in separate terminals there. From apps/web start `npm.cmd run dev`. The signed browser suite supplies disposable local identities and a synthetic model for verification without live credentials. [Worker operations](WORKER_OPERATIONS_GUIDE.md) · [Verification](TESTING.md)
