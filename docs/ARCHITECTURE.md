# Architecture

## Phase 1 boundary

The runtime contains the FastAPI health routes `/health` and `/api/v1/health`, a request ID and safe error envelope, and one dynamic Next.js page. The Next.js server probes the API on request with a deadline and no cache. Health routes measure service liveness. The business migration tracks the initial revision. Lab-only checkpoint and provider code lives in `apps/api/experiments` and is unwired from the runtime.

The following architecture describes the classroom service to be built in later phases.

```mermaid
flowchart LR
    Student --> Web["Next.js web and BFF"]
    Web --> Auth["Supabase Auth"]
    Web --> API["FastAPI"]
    API --> DB[("Business database")]
    Worker --> DB
    Worker --> Graph["LangGraph"]
    Graph --> CP[("Checkpoint store")]
    Graph --> Provider["Gemini adapter"]
```

## Proposed modules

| Location | Responsibility |
| --- | --- |
| `apps/web` | Pages, feature components, Supabase sessions, same-origin BFF and generated API client |
| `apps/api/classroom/domain` | Quiz validation, grading, evidence and lifecycle rules |
| `apps/api/classroom/services` | Application commands, ownership and repository ports |
| `apps/api/classroom/workflow` | Graph, state, role prompts and checkpoint adapter |
| `apps/api/classroom/adapters` | Gemini, database repositories and Supabase JWT verification |
| `apps/api/classroom/http` and `worker` | API and worker entry points |

Use a modular monolith with a separate worker process and the same Python package. Next.js owns presentation and same-origin forwarding. FastAPI verifies identity, validates commands, and serves read projections. Services contain submission, grading, memory, and lifecycle rules. Repositories implement ownership and transaction boundaries. The worker runs versioned graphs through a typed provider interface for text and structured responses. Prompt/model versions are recorded with generated artifacts. Provider limits, normalized errors, deadlines, correlation IDs, and usage are captured per call.

## Phase 2A provider boundary

Applications depend on `LLMProvider`, with typed `GenerationRequest`, `GenerationResult[T]`, and normalized `ProviderError`. The async context manager `open_provider(settings)` selects Gemini and owns SDK client lifecycle. Supply the resulting provider through dependency injection. Keep one instance per application or worker lifecycle to reuse connections and enforce the instance-wide concurrency limit. The synthetic smoke script is the current caller. FastAPI starts independently of Gemini.

The Gemini adapter keeps one overall deadline per request, bounds concurrent attempts, and validates structured results against the caller's Pydantic model. The shared contract contains no SDK types. See the [Phase 2A report](PHASE_2A_REPORT.md) for routing, retry and validation decisions.

## Phase 2B agent boundary

`classroom.domain` owns immutable topic, concept, lesson, quiz, response and evidence models and deterministic grading. `classroom.agents` owns versioned prompt templates and four independently injectable agents. Teacher and Quiz Master select prior observations using concept membership. Classmate accepts only the current topic and explanation. Tracker compares IDs in Python and requests model feedback only for wrong choices.

Use `InternalQuiz.for_learner()` for pre-submission output. It returns a separate DTO, with no answer-key field. Tracker results contain designated answers and are appropriate only after submission. The quiz quality gate can reject structurally valid items through an injected reviewer. A structural pass alone cannot verify educational correctness.

## Phase 2C workflow boundary

`classroom.workflow` implements a fixed LangGraph graph and the internal `ClassroomEngine` service. Quiz Master and Classmate read the same explanation and own distinct state keys. A list-form fan-in waits for both before Teacher answers doubts. The engine publishes only the learner DTO and pauses for a validated submission. Grading and Tracker feedback run in separate checkpointed nodes, so a known feedback failure can retain the real score and expose a safe diagnostic.

The engine uses synchronous checkpoint durability and per-instance locks. It accepts supplied context and returns observations for later persistence. The fuller cross-worker and business transaction model below remains Phase 2D and Phase 3 work. See the [Phase 2C report](PHASE_2C_REPORT.md).

## Phase 2D business persistence

`classroom.storage` separates catalog, assessment and memory repositories from the injected `PersistentClassroom` and `StudentMemoryService`. A lesson and its epoch are recorded before generation. The published quiz is materialized from a durable learner-safe interrupt. A transaction accepts the submission and saves its deterministic score before the engine runs external feedback. Final feedback and compact observations commit together after comparing checkpoint grading with stored grading.

The business database is the source of truth for assessment acceptance and memory invalidation. Checkpoints track executable progress. A retry republishes a paused checkpoint whose business commit failed, or resumes a previously accepted answer set. PostgreSQL owner-row locking and the SQLite writer lock serialize conflicting business writes. The same-process owner guard coordinates engine invocations and memory invalidation. Distributed provider execution and fencing remain outside this implementation. See the [Phase 2D report](PHASE_2D_REPORT.md).

## Phase 2E adaptive context

`AdaptiveClassroom` builds a versioned context from reviewed topic focus concepts and one-hop prerequisite/related links. The owner-scoped memory repository ranks eligible evidence before the existing Teacher and parallel generation steps. Phase 2E keeps the workflow topology. A private context field carries the primary target and original question text for duplicate detection. Learner projections carry only boolean adaptation signals.

The assessment repository validates the context against current evidence before generation, binds the application-selected target in the quiz publication transaction, and evaluates it during finalization. Retest credit and memory suppression depend on accepted question evidence and its ordering. Read and write transactions end before any provider call. See the [Phase 2E report](PHASE_2E_REPORT.md).

## Target graph contract with business persistence

| Node | Inputs | Writes |
| --- | --- | --- |
| recall | Owner, catalog topic, current memory epoch | Up to three observations and one optional remediation target |
| teach | Topic and selected context | Validated explanation |
| quiz | Topic, explanation, target and allowed concept IDs | Private quiz snapshot with stable item IDs and validated keys |
| classmate | Topic and explanation | Two validated doubts |
| answer_doubts | Explanation and doubts | Two matched replies |
| take_quiz | Published quiz reference | Interrupt payload with internal reference, then accepted submission ID |
| track | Persisted submission and immutable quiz | Deterministic score and validated, item-ID-keyed notes for misses |

Use fixed edges from teach to quiz and classmate, then a list-form join into answer_doubts. Every branch must finish for the barrier. Validation or timeout on a mandatory branch fails preparation and offers retry where safe. Each parallel node writes its own state key. Keep learner IDs and thread IDs inside trusted services. Keep the interrupt before any node side effect. Use the same thread on resume, with the graph version pinned for active runs. Treat state as private and build dedicated HTTP projections. See [LangGraph control flow](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow), [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), and [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers).

## Target durability and recovery

1. Create a lesson and generation job in one transaction. The worker claims the job, executes until the interrupt, and publishes the public quiz snapshot plus an opaque gate token only after a durable checkpoint exists.
2. Validate owner, token, status, exact answers and request fingerprint. Persist the submission and resume job atomically before acknowledging. A unique lesson-to-submission constraint prevents a second attempt from another tab.
3. The worker resumes with the persisted submission ID. Tracking materializes grading and observations using one business transaction with idempotent identifiers. A permanent Tracker failure still produces a real deterministic score with a visible explanation-unavailable state and no invented notes.
4. Reconcile checkpoint and business state independently. A paused checkpoint with an unpublished quiz can be projected again. A run that consumed resume is inspected and continued from its durable point, never blindly resumed twice. A committed result can be re-projected under the same identifiers.

Workers hold a per-lesson execution lock across graph invocation and fence business writes by job generation. Use a dedicated PostgreSQL session lock plus renewable job lease. An expired lease cannot authorize a second graph writer while the lock is held. Cancel on connection or ownership loss and test that any stale process cannot continue checkpoint writes before enabling multiworker mode. Until that gate passes, deploy one graph worker. SQLite development uses one worker. Provider calls are at-least-once under ambiguous timeouts. Persist job and attempt status, use bounded retries and per-learner/global limits, and avoid holding a business transaction across a model call.

Poll lesson status initially. Set queue age, graph/branch latency, provider spend, retry and failure metrics. Scale worker concurrency against measured provider and DB capacity. Use a managed runtime and separate migration operation once hosting is chosen.


## Integrated classroom worker

The supported composition is the owner-scoped ClassroomApplication from open_classroom_application. It acquires a business database worker guard, wires the existing agents, graph, repositories and adaptive policy, and releases its resources when the worker exits. Provider calls remain outside business transactions. See the [integrated lifecycle and recovery diagram](CLASSROOM_ENGINE_GUIDE.md).


## Phase 3A authentication

Phase 3A comprises a Next.js App Router session boundary, an independently verified API bearer principal, and an idempotent learner account repository. See the [authentication flow](PHASE_3A_REPORT.md) and [setup](SUPABASE_AUTH_SETUP.md).


## Phase 3B durable jobs

Phase 3B composes the existing classroom engine in an admitted worker with renewable queue leases. Fencing covers job state and owner-scoped business write transactions. The saver remains separate and still requires one graph worker per database. See the [worker diagrams](WORKER_OPERATIONS_GUIDE.md).


## Phase 3C classroom API

The Next.js gateway forwards an allowlisted classroom request using the verified session token. FastAPI reads authoritative business projections and schedules writes through the durable command service. Only the designated worker executes the graph. See the [sequence diagrams](CLASSROOM_API_GUIDE.md).


## Phase 3D classroom workspace

The workspace layout verifies Supabase identity. Client components call the existing same-origin gateway and generated contracts. No new backend endpoint or worker protocol was added.

Phase 3 verification on the PR #24 baseline uses the [current platform design](PLATFORM_ARCHITECTURE.md).
