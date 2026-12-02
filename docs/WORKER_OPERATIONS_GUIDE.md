# Durable classroom worker

Run the API and the worker as separate processes. The only current HTTP account endpoint is `GET /v1/me`. A future authenticated API will call the internal `ClassroomCommands` service. It accepts a verified `Principal`, an operation, and an idempotency token. The verified subject scopes every command and status lookup.

```mermaid
flowchart LR
  Caller[Trusted caller with verified principal] --> Command[Atomic command transaction]
  Command --> DB[(Business DB)]
  Worker[Admitted graph worker] --> Claim[Claim or renew lease]
  Claim --> DB
  Worker --> App[Existing classroom application]
  App --> Provider[Gemini provider]
  App --> Graph[LangGraph and per-lesson lock]
  Graph --> Saver[(Checkpoint store)]
  App --> Fence[Check owner and lease in effect transaction]
  Fence --> DB
```

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running: Claim and increment generation
  running --> running: Renew or reclaim with new generation
  running --> queued: Retry at persisted time
  running --> succeeded: Successful effect or verified committed effect
  running --> failed: Permanent error or attempts exhausted
  running --> recovery_required: Invalid or unavailable graph evidence
```

## Windows setup

Set the database and optional overrides in the ignored `apps/api/.env` based on `apps/api/.env.example`. Use a configured Gemini key and an available Gemini model to execute real classroom work. Business migration and checkpoint initialization require no Gemini key.

```powershell
Set-Location apps/api
uv sync --locked
uv run --locked alembic upgrade head
uv run --locked python -m classroom.worker --init-checkpoints
```

Then use two PowerShell terminals in `apps/api`:

```powershell
uv run --locked python -m classroom
```

```powershell
uv run --locked python -m classroom.worker
```

SQLite defaults to a separate file beside the business database with suffix `.checkpoints.sqlite`. For PostgreSQL configure `DATABASE_URL` and the direct or session-pooled PostgreSQL `WORKER_CHECKPOINT_DSN`. Keep the checkpoint schema separate from Alembic. Run checkpoint initialization serially before starting the worker. The worker seeds the reviewed catalog during admitted startup. The API starts independently and only handles existing HTTP routes.

The worker accepts Ctrl+C to stop claiming and drain pending tasks. After the shutdown deadline it cancels the active tasks and waits for local coroutine cleanup. Cancelled jobs retain their lease so they can be recovered after expiration. An operator with direct business database access can inspect an owner-scoped status without requiring a provider.

```powershell
uv run --locked python -m classroom.worker --learner '<learner-uuid>' --job '<job-uuid>'
uv run --locked pytest tests/test_jobs.py -ra
```

Set `TEST_POSTGRES_DSN` to a disposable instance for PostgreSQL tests. Tests use synthetic learners and provider doubles. Do not aim tests at a database containing learner data.

## Configuration

| Setting | Default | Meaning |
| --- | --- | --- |
| `WORKER_ID` | Generated UUID | Lease identity for this process |
| `WORKER_POLL_SECONDS` | 1 | Poll interval |
| `WORKER_LEASE_SECONDS` | 60 | Initial and renewed lease duration |
| `WORKER_HEARTBEAT_SECONDS` | 10 | Keep at or below one third of the lease duration |
| `WORKER_MAX_ATTEMPTS` | 5 | Total durable claims per command |
| `WORKER_OWNER_QUEUE_LIMIT` | 20 | Maximum queued and running jobs accepted per owner |
| `WORKER_RETRY_BASE_SECONDS`, `WORKER_RETRY_MAX_SECONDS` | 2 and 60 | Bounds for exponential backoff with jitter |
| `WORKER_CONCURRENCY` | 1 | Bounded local execution within the admitted process |
| `WORKER_SHUTDOWN_SECONDS` | 20 | Drain deadline before cancellation |
| `WORKER_CHECKPOINT_FILE` | Adjacent SQLite file | Optional separate local checkpoint path |
| `WORKER_CHECKPOINT_DSN` | Unset | Required secret DSN for PostgreSQL checkpoint storage |

## Durability and failure policy

Preparation reserves an owned lesson and receipt in the same commit as the job. The worker obtains current reviewed context when it first executes a reserved lesson. Once a checkpoint exists, preparation reconciles its saved context. A successful publication is the source of truth for already-applied preparation. Submission acceptance commits the immutable answer set, deterministic grade, receipt, and job together. Multiple tokens for equivalent accepted answers point to the one resume job. Memory clearing invalidates the old epoch and queues deletion in one transaction. Deletion can continue for a paused or inactive account because it only removes already-marked checkpoint context.

Tokens and canonical request digests are scoped by owner, operation and resource. Records have no automatic expiry in this milestone. Per-owner queue caps bound active jobs. Later retention work must retain the one-assessment constraint and define receipt and job deletion as part of account erasure. The cleanup worker processes bounded batches. If cleanup attempts are exhausted, pending checkpoint markers remain authoritative for operator reconciliation.

Transient preparation provider failures leave their graph node retryable. The worker persists backoff for temporary provider, storage and checkpoint errors. Provider transport retries inside worker jobs are disabled. Quiz-specific bounded correction may still run. Tracker failure preserves deterministic grading with feedback unavailable. Permanent failures terminate, and missing or mismatched checkpoint evidence results in `recovery_required`. A last-attempt process exit is reconciled from committed business effects where possible. Recovery never fabricates graph content. External calls can repeat after a crash.

A job claim, renewal and finish use short business transactions. PostgreSQL claims use row locks with SKIP LOCKED and SQLite claims use a write statement inside a writer transaction. Fenced business effects verify learner, current generation and lease before applying writes. The service rejects stale account and epoch for preparation and resume. The checkpoint saver is a separate transactional boundary. One graph worker per database stays mandatory. Use one canonical local SQLite file or a PostgreSQL session-level advisory lock. A lost PostgreSQL guard connection stops execution when detected. Confirm the previous process has stopped before admitting a replacement. Neither an expired lease nor a database failover proves graph writes have stopped. Phase 3B provides no distributed checkpoint write fence. [PostgreSQL SELECT](https://www.postgresql.org/docs/current/sql-select.html) · [PostgreSQL advisory locking](https://www.postgresql.org/docs/current/explicit-locking.html)

Logs record job ID, kind, state, attempt, age, elapsed duration, renewal outcome, retry delay and normalized category. They omit user identifiers, tokens and educational content. In production-like tests, ensure the database and log sinks are restricted. Real enrollment and deployment require separate approval.
