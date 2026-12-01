# Classroom engine integration

Phase 2F exposes a typed Python application service for trusted callers. Use `open_classroom_application(database_url, saver, provider)` for the lifetime of one classroom worker. The caller opens and closes the provider and checkpoint saver. Apply Alembic first and initialize PostgreSQL checkpoint tables separately when using PostgreSQL. All learner operations take the trusted owner UUID explicitly. The developer-only synthetic bootstrap registers the reviewed catalog and a UUID-only identity.

```mermaid
flowchart TD
    A[Owner and reviewed topic] --> B[Adaptive service selects relevant evidence]
    B --> C[Teacher explanation]
    C --> D[Quiz Master]
    C --> E[Classmate doubts]
    D --> F[Teacher answers doubts]
    E --> F
    F --> G[Durable checkpoint interrupt]
    G --> H[Publish immutable quiz and learner view]
    H --> I[Validate answers and commit deterministic score]
    I --> J[Resume checkpoint with accepted answers]
    J --> K[Tracker feedback when needed]
    K --> L[Finalize memory evidence and retest transaction]
    L --> M[Completed results and history]
    L --> B
```

| Operation | Contract |
| --- | --- |
| `start_lesson(owner, topic_id, lesson_id=...)` | Use a reviewed topic ID. Supply the same lesson UUID when retrying the same intent. Omitting it starts a new lesson. |
| `get_status` and `get_lesson` | Status and typed view. Draft and unpublished checkpoint content is hidden. The learner quiz has no answer key. |
| `assessment_availability` | Unavailable, ready, accepted, completed or recovery required. An accepted assessment can expose aggregate counts before feedback completes. |
| `submit_answers` | One bounded typed tuple with exactly one answer for each published question. A repeated equivalent submission returns the stored outcome. Conflicting answers are rejected. |
| `get_result` | Completed assessment with deterministic per-question results, tentative feedback and retest flags. |
| `history` and `memory` | Bounded, newest-first owner-scoped projections. The memory view excludes observation IDs and original answers. |
| `clear_memory` and `retry_checkpoint_cleanup` | Advance the current epoch and invalidate stale lessons. Cleanup can remain pending after the business action succeeds. |
| `reconcile` | Reuse an existing preparation checkpoint, verify a published quiz, resume an accepted assessment or read a completed lesson. |

State and errors are documented in the [API specification](API_SPEC.md). Failure between checkpoint completion and publication keeps content hidden while preparation reconciliation recovers the same lesson. Submission acceptance and deterministic scoring commit before graph resume. If the graph has advanced ahead of business finalization, retry uses the same accepted answers and finalizes only once. A missing, invalid or mismatched published checkpoint returns `recovery_required`. Retain any accepted aggregate grade and escalate recovery or start a new lesson with an explicit new ID. An existing completed result is readable from business records independently of the checkpoint. A terminal graph failure remains visible as a failed lesson. Memory epoch changes make stale work ineligible to write new evidence, and pending cleanup remains retryable.

The supported composition acquires a nonblocking OS file lock adjacent to a canonical SQLite database path or a PostgreSQL session advisory lock. Keep a single canonical path on a local filesystem and use one logical worker per business database. Use direct PostgreSQL or session pooling so the lock remains attached to its dedicated connection. The guard rejects a second cooperating worker, and owner locks serialize writes inside the admitted process. Await or cancel outstanding operations before closing the application context. Provider calls run outside business transactions and may repeat after a crash, deadline or cancellation. PostgreSQL guard connection loss and database failover have no distributed write fencing. Phase 3 needs durable job ownership, leases with fencing, and an authentication boundary before multiple workers or real learners are supported.

## Windows PowerShell demonstration

From the repository root, configure the Gemini key in the ignored `apps/api/.env` using `apps/api/.env.example`. Set the model there to one available to your project. Use synthetic answers only.

```powershell
Set-Location apps/api
uv sync --locked
New-Item -ItemType Directory -Force data | Out-Null
$env:DATABASE_URL = 'sqlite+aiosqlite:///./data/phase2f-demo.sqlite'
uv run --locked alembic upgrade head
$learner = [guid]::NewGuid().ToString()
uv run --locked python -m experiments.classroom_demo --learner $learner --topic ohms-law --next-topic electric-power
```

The demo prints the lesson UUID before generation and pauses for A–D choices. Try an incorrect response to a current, voltage or resistance question in the first lesson. A second lesson includes a targeted retest only when suitable evidence was successfully inferred and persisted. Use the same SQLite files and replace the placeholder with the printed UUID to reopen a lesson.

```powershell
$lesson = '<printed-lesson-uuid>'
uv run --locked python -m experiments.classroom_demo --learner $learner --lesson $lesson --next-topic electric-power
```

The command uses the configured Gemini provider. The default checkpoint file is adjacent to the business database with suffix `.checkpoints.sqlite`. The CLI exits with a configuration message when Gemini credentials are unavailable.
