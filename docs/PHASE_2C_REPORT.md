# Phase 2C LangGraph classroom orchestration

## Scope and base

Phase 2C proceeds under the owner's approved development exception. Live Gemini verification, educational accuracy evaluation and independent review remain open. GitHub showed Phase 2B commit `0f04f94` on the open PR #4 and outside `origin/main`. This milestone branches from that commit and targets `feature/phase-2b-classroom-agents` for stacked review. [Phase 2B PR](https://github.com/knight384/AI-classroom-prototype-model-project/pull/4).

## Implemented graph

```mermaid
flowchart TD
    Start([START]) --> Context[Load supplied context]
    Context --> Teach[Teacher explains]
    Teach -->|success| Quiz[Quiz Master]
    Teach -->|success| Classmate[Classmate raises doubts]
    Teach -->|failure| Failed[Failed]
    Quiz --> Join[Join both branches and answer doubts]
    Classmate --> Join
    Join -->|success| Ready[Validate readiness]
    Join -->|failure| Failed
    Ready -->|valid| Collect[Interrupt with learner-safe lesson]
    Ready -->|invalid| Failed
    Collect -->|invalid raw resume| Collect
    Collect -->|validated submission| Grade[Grade in Python]
    Grade --> Analyze[Analyze wrong answers if any]
    Analyze --> Final[Finalize score and feedback status]
    Final --> End([END])
    Failed --> End
```

Both parallel nodes read the same lesson explanation. Each owns independent output, metadata and error keys. The list-form fan-in runs once after both finish. Known branch failures are captured without discarding the other branch's output. The workflow stops before publication if either required branch fails. Agent injection preserves the underlying provider's concurrency policy. See [LangGraph parallel branches](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) and [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts).

## State and public boundaries

`ClassroomState` is a typed dictionary of JSON-compatible data. Version 1 stores the internal lesson ID, supplied context reduced to relevant observations, explanation, private quiz, doubts and answers, accepted submission, score, observations and normalized failure state. Node boundaries reconstruct existing domain DTOs. Prompt versions are present in completed agent metadata. Provider clients and saver connections are injected outside state.

The engine supports `start_lesson`, `get_status`, `get_lesson`, `submit_answers`, and `get_assessment`. Status progresses from created to lesson generation, assessment generation, awaiting answers, processing submission, grading, and completed or failed. The engine exposes the quiz after a durable interrupt exists. Learner projections contain no answer keys, prior notes, raw execution metadata or checkpoint identifiers. Completed assessments contain the deterministic score and inferred observations. The private thread mapping derives its address from the lesson UUID and is not an authorization boundary. The service is for trusted in-process callers. No HTTP classroom endpoints or identity checks are introduced.

## Durability and replay

Use `open_sqlite_checkpoints(Path(...))` with one local worker. SQLite saver DDL is handled by the SDK. For PostgreSQL, invoke `initialize_postgres_checkpoints(dsn)` in a separate serialized setup job before opening `open_postgres_checkpoints(dsn)` in the worker. Both open functions are async context managers. Business Alembic migrations remain separate. Windows async PostgreSQL callers need the existing database runner or a compatible selector event loop.

The engine calls LangGraph with synchronous checkpoint durability. The interrupt contains a learner DTO and has no irreversible work before it. The engine validates exact answer coverage and IDs before issuing `Command(resume=...)`; the interrupt node also validates returned values and re-pauses on invalid raw resume. Grading and feedback are distinct nodes. If Tracker raises a normalized provider or output error, finalization preserves the real score with a safe feedback-failure category. Cancellation propagates. A pending node can be resumed from its latest saved checkpoint.

Inside one engine instance, per-lesson locking serializes submissions. Identical valid replays return the existing result or advance pending work, including when answer ordering differs. A conflicting accepted submission fails. Replaying a completed lesson never regenerates its quiz. The result does not promise exactly-once provider calls. A crash at the external-call boundary may repeat generation. Cross-worker locking, a business-level submission uniqueness constraint, an acceptance outbox, global admission control and reconciliation are deferred. In particular, acceptance is only durable once the graph records it. Do not treat a request acknowledgement and graph checkpoint as one business transaction.

## Verification

Run the following from `apps/api`. For full verification set `TEST_POSTGRES_DSN` to an isolated PostgreSQL test database. The two restart tests use separate OS processes and a synthetic provider that rejects all generation during successful resume.

| Check | Result |
| --- | --- |
| `uv sync --locked` | Passed with the existing lock. |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed. |
| `uv run --locked pytest -ra` | **115 passed in 62.00 seconds**, including 96 previous regressions and 19 orchestration tests. Both new separate-process restart tests passed against SQLite and real PostgreSQL 18.7. No tests skipped. |
| Secret and documentation link scans | Passed. Verified 82 staged paths, credential patterns, environment templates and documentation links. |
| Live Gemini and factual evaluation | Deferred under the approved exception. Simulated responses do not establish live provider access or educational accuracy. |

## Changed files and Phase 2D readiness

Added workflow contracts, graph composition, internal engine, saver lifecycle functions and integration tests. Extracted reusable submission validation and let Tracker analyze an existing grade to checkpoint grading separately. Updated README, architecture, testing, security, database, roadmap and task guides. Lockfiles and frontend are unchanged.

Phase 2D can build on the internal engine after review and separate approval. Plan for atomic business submission acceptance, durable job ownership, checkpoint and business-state reconciliation, and tests for duplicate delivery across independent workers. Phase 2D has not started.
