# Phase 2D transactional assessment and learner memory

## Scope and branch

Phase 2C was merged in PR #6. This branch starts from verified `origin/main` commit `212de59`, which contains `c3ea970` and the complete Phase 2C application tree. The owner approved development while deferring live Gemini verification, educational accuracy evaluation and remaining independent review. [Phase 2C PR](https://github.com/knight384/AI-classroom-prototype-model-project/pull/6).

## Implemented schema

```mermaid
erDiagram
    LEARNERS ||--o{ LESSONS : owns
    TOPICS ||--o{ LESSONS : describes
    TOPICS ||--o{ TOPIC_CONCEPTS : maps
    CONCEPTS ||--o{ TOPIC_CONCEPTS : maps
    LESSONS ||--o| QUIZZES : publishes
    QUIZZES ||--o{ QUESTIONS : contains
    TOPIC_CONCEPTS ||--o{ QUESTIONS : authorizes
    QUIZZES ||--o| SUBMISSIONS : accepts
    SUBMISSIONS ||--o{ ANSWERS : supplies
    QUESTIONS ||--o| ANSWERS : receives
    SUBMISSIONS ||--o| ASSESSMENTS : scores
    LESSONS ||--o{ MEMORY_OBSERVATIONS : fixes_epoch
    ANSWERS ||--o| MEMORY_OBSERVATIONS : originates
    QUESTIONS ||--o| MEMORY_OBSERVATIONS : fixes_concept
    MEMORY_OBSERVATIONS ||--o{ RETEST_TARGETS : targets
    LESSONS ||--o{ RETEST_TARGETS : scopes
    QUESTIONS ||--o| RETEST_TARGETS : asks
    ANSWERS o|--o| RETEST_TARGETS : resolves
```

| Table | Keys and retained data |
| --- | --- |
| `learners` | UUID, UTC creation time and monotonic memory epoch. No identity profile fields. |
| `topics`, `concepts`, `topic_concepts` | Stable reviewed slugs, names, catalog version and ordered many-to-many associations. |
| `lessons` | UUID, owner, topic and epoch, status, graph version, context fingerprint, timestamps and checkpoint cleanup markers. |
| `quizzes`, `questions` | One quiz per lesson. Public lesson snapshot plus separately keyed private questions, scoped concepts, stable IDs and unique positions. Questions and answer keys are immutable through the repository. |
| `submissions`, `answers` | One accepted UUID per lesson, timestamp and one selected option per scoped question. Per-question correctness is stored. |
| `assessments` | One record per accepted submission and lesson. Deterministic totals, feedback status, separate detailed feedback and completion time. |
| `memory_observations` | Deterministic UUID per evidence pair, scoped owner, originating lesson and answer, reviewed concept, epoch, compact tentative note, status, UTC timestamps and model/prompt versions. |
| `retest_targets` | Explicit association from a later scoped question to an observation. On resolution, links to the specific correct answer. |

Revision `0002_student_memory` adds these tables, ownership-preserving composite foreign keys, uniqueness and check constraints, and publication, recall and cleanup indexes. The migration is incremental from untouched `0001_foundation`. Run `uv run --locked alembic upgrade head` explicitly against the intended business database. The runtime factory enables SQLite foreign-key enforcement and opens pooled sessions without creating tables. SQLite round-tripped timestamps are projected as UTC. LangGraph schema setup remains separate. Automated migration tests use disposable SQLite files and PostgreSQL schemas. The SQLite collision test confirms that a failed upgrade does not advance the revision. Partial SQLite DDL can remain even when the revision marker stays at the previous version.

## Repository interfaces and consistency boundaries

| Interface | Use |
| --- | --- |
| `CatalogRepository` | Register reviewed topics and ordered concepts. Register UUID-only learners from trusted code. |
| `AssessmentRepository` | Create an owned lesson, publish an immutable quiz, accept or retrieve a submission, and retrieve or finalize a durable assessment. |
| `MemoryRepository` | Read current-epoch observations with optional concept/status filters and a bounded recency-ordered result. Explicitly bind and resolve a retest, or advance the epoch and track checkpoint cleanup. |
| `PersistentClassroom` | Orchestrate persistence around the existing engine, using owner-scoped learner projections and recovery from saved submissions. |
| `StudentMemoryService` | Invalidate old contexts transactionally, then attempt checkpoint deletion and expose pending cleanup for retry. |

1. Start saves the owned lesson and epoch before generation. The service hides a checkpoint-only quiz until immutable business publication commits. Repeating start with the same lesson ID and context can republish the durable paused graph.
2. Accept validates complete answers against the immutable quiz and commits one submission, question results and deterministic score together. Identical answers in any order replay the accepted record. A different accepted answer set conflicts. Independent transactions serialize via an owner-row lock on PostgreSQL or the SQLite writer lock. Database uniqueness is the final protection.
3. The engine stays outside business transactions. Recovery uses the stored accepted answers and the existing checkpoint. If finalization failed after the graph completed, retry reads the saved graph result and commits feedback, compact observations and lesson completion without regenerating the lesson. If the checkpoint disappears, the durable score survives, and the service cannot reconstruct missing executable graph state automatically.

## Memory and security

Questions, answers and observations carry composite ownership and evidence keys. The caller must supply the owner UUID from trusted internal code. Authenticated ownership remains Phase 3 work. Before submission only the learner DTO is exposed. Do not publish private keys, checkpoint addresses or raw state.

A memory note records a possibility inferred from an incorrect answer. Detailed correction text lives in the assessment rather than recall. A new context with relevant old notes requires an expected epoch. Clearing advances the learner epoch, deletes observations and retest links, invalidates unfinished lessons and removes saved learner lesson prose and detailed feedback. Scores and immutable grading evidence remain under separate retention. Checkpoint deletion follows database invalidation, and failures are tracked as pending. The operation is internal and makes no full-erasure promise for backups or unfenced worker executions.

Explicit retesting binds one question to one unresolved, current-epoch observation with the same reviewed concept before submission. Only a later correct answer can resolve it, and its answer remains linked. Adaptive ranking, retest selection and broader resolution policy are Phase 2E work.

## Verification

| Check | Result |
| --- | --- |
| `uv sync --locked` | Passed with the existing lock. |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed. |
| `uv run --locked pytest -ra` | Full run: **131 passed, one failed, zero skipped** in 373.65 seconds. All 17 persistence cases passed. The legacy PostgreSQL checkpoint subprocess exceeded its 30-second startup budget. The test-only timeout was raised to 90 seconds. The focused rerun passed both legacy SQLite and PostgreSQL cases in 47.49 seconds. Across these runs every one of the 132 cases passed. |
| Secret and documentation link scans | Passed for staged paths, credential patterns, safe env templates and relative links. |
| Clean SQLite `alembic upgrade head` and `alembic check` | Reached `0002_student_memory`. No schema drift detected. |
| Live Gemini and educational evaluation | Deferred under the approved exception. |

## Changed files and Phase 2E readiness

Added `classroom/storage` schema, database lifecycle, contracts, repositories and injected services. Extended the workflow engine with internal quiz, feedback-metadata and checkpoint deletion operations. Added Alembic revision `0002_student_memory` and persistence tests and fixtures, updated migration test expectations and the legacy restart harness timeout, and updated project guidance.

The persistence interfaces can support Phase 2E after review and separate approval. This milestone uses same-process coordination between classroom execution and memory clearing. Use one shared memory service and engine per worker so those operations share the same owner guard. Distributed worker leases and fencing, business jobs and outbox handling, repair of missing checkpoint state, and a formal retention and erasure policy remain open. Database uniqueness does not guarantee exactly-once provider calls. Phase 2E has not started.
