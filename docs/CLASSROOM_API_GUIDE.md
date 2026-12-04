# Authenticated classroom API

FastAPI serves the business database projections. It verifies the Supabase bearer token and active learner account. The verified subject is the only ownership input. Next.js exposes an allowlisted same-origin gateway at `/api/classroom`, forwards a server-side bearer token, and validates Origin on writes. Both boundaries return private, no-store responses. See [API specification](API_SPEC.md) and the generated OpenAPI contract.

## Lesson preparation

```mermaid
sequenceDiagram
  Browser->>Next: POST lesson with idempotency key
  Next->>API: Verified session token and reviewed topic
  API->>DB: Commit lesson, job, receipt
  API-->>Browser: 202 and Location
  Worker->>DB: Claim preparation
  Worker->>Graph: Generate and checkpoint
  Worker->>DB: Publish quiz and gate together
  Browser->>API: Poll owned status
```

## Submission

```mermaid
sequenceDiagram
  Browser->>API: Gate and three answers via same-origin gateway
  API->>DB: Verify owner, gate and receipt under owner lock
  API->>DB: Commit accepted submission, grade, resume job and receipt
  API-->>Browser: 202 and same lesson status URL
  Worker->>Graph: Reconcile accepted answers
  Worker->>DB: Finalize score and feedback
```

## Memory clearing

```mermaid
sequenceDiagram
  Browser->>API: DELETE memory with idempotency key
  API->>DB: Advance epoch, invalidate context, queue cleanup
  API-->>Browser: 202 with operation ID
  Worker->>Checkpoint: Purge marked checkpoints
  Worker->>DB: Update cleanup status
  Browser->>API: Poll cleanup operation
```

## Local PowerShell setup

Use the [Supabase setup](SUPABASE_AUTH_SETUP.md) and [worker guide](WORKER_OPERATIONS_GUIDE.md). In `apps/api`, set the following isolated development key in the API terminal or its ignored environment file. Keep the key stable across restarts to preserve active gates and page cursors. Use a separate randomly generated key in each environment.

```powershell
$env:CLASSROOM_SIGNING_KEY = (uv run --locked python -c "import secrets; print(secrets.token_hex(32))").Trim()
uv run --locked alembic upgrade head
uv run --locked python -m classroom.worker --init-checkpoints
uv run --locked python -m classroom
```

Start the worker in a separate terminal with `uv run --locked python -m classroom.worker` and the same business database. The worker requires Gemini configuration and seeds the reviewed curriculum in the business database. Start the web app from `apps/web` with `npm.cmd run dev` after its normal Supabase configuration. There is no classroom screen in this milestone.

Readiness checks API authentication and signing configuration plus database access and the classroom schema. It does not probe Gemini, Supabase network availability or worker heartbeat. Without a worker, accepted work stays queued. Check the status URL rather than treating a 202 as completion. A single graph worker remains mandatory.

## Client behavior and limits

- Retry writes with the original `Idempotency-Key` and unchanged payload. Identical accepted assessment retries work after gate expiration. A new submission key after acceptance is rejected.
- Gate tokens bind the persisted random gate ID, lesson, owner and expiry with a versioned HMAC. A reload reissues the same gate before expiration. Expired lessons require a new preparation. The signing material is separate from provider credentials.
- History and memory use newest-first timestamp and UUID keyset pages, default 20 and maximum 50. Encrypted cursors are scoped to the learner and resource. Clearing also invalidates old memory cursors.
- Command admission has a database-backed rolling per-owner budget of `CLASSROOM_COMMAND_LIMIT` new successful commands per 60 seconds and the existing active job limit. Replayed receipts leave the budget unchanged. HTTP 429 includes `Retry-After`. Infrastructure-level abuse and availability controls remain separate.
- Retry requeues an exhausted, safely resumable job once per lesson stage. Recovery-required failures preserve accepted aggregate scores and require operator investigation. Missing or mismatched checkpoints never become new assessments.
- The browser client in `apps/web/src/lib/classroom-api.ts` uses generated payload types, normalized error codes and cancellable bounded polling. Poll while queued, generating or scoring, or while a memory operation is pending. It honors numeric retry delays on transient errors.
- Before completion the API withholds answer keys. Completed results may include selected and correct choices and tentative corrective feedback. Memory clearing is scoped to learning memory and checkpoint context. Account and backup erasure need separate controls.

## Future proposals

Conversational tutoring, character presentation, notes, flashcards, document intelligence, educational animations and video, narration, whiteboards and revision tools remain separate proposals. The API and worker can add reviewed resource contracts or job kinds after approval. The current scope is the adaptive classroom.
