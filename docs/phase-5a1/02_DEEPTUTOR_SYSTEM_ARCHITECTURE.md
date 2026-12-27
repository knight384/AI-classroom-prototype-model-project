# 02 · From chat input to durable reply

Source references use the [pinned index](12_SOURCE_EVIDENCE_INDEX.md). This is a static call-path reconstruction. Branches differ by workspace, installed capability and runtime mode.

## One learner turn

1. In web/features/chat/ChatStateAdapter.tsx the adapter constructs UnifiedTurnClient around line 2614 and builds a command near 3537. S088 assembles options including persona. S089–091 separate socket creation, command identity and acknowledgment, event conversion and sequence handling. Acknowledgment alone does not prove an educational result.
2. S001 creates FastAPI with lifespan and middleware. S002 registers a router-relative /ws. Its message/start_turn branch calls turns.start_turn at line 223. The subscription path forwards after_seq to subscribe_turn at 144. S003 TurnApplicationService resolves session state, handles submission identity, replacement, cancellation and user replies. A replace operation may need to wait for cancellation of an admitted turn.
3. S005 and S055 prepare the session request. S119 assembles a UnifiedContext (S004) carrying turn and workspace state. S006 resolves visible persona context around 672–686 and iterates turn_engine.execute around 1178. S007 delegates to ChatOrchestrator. S008 resolves a capability, manages a StreamBus and invokes capability.run(context, bus) at 168. S012 ChatCapability delegates to AgenticChatPipeline. This dispatch supports varied tasks without establishing the classroom's four-agent ordering.
4. S010 ToolRegistry handles tool discovery, schemas and execution. S011 CapabilityRegistry resolves executable capabilities. A tool is an operation a capability may request. Registration alone must never confer authority. S009 emits content, progress, tool events, source references and results and supports user-input pauses. S006 handles live publication and assistant reply saving. S013 SQLiteSessionStore implements append_events, append_turn_event and get_events. S014 provides a PocketBase alternative. Neither is a drop-in LangGraph checkpoint store.
5. On reconnect S003 consults persisted events and coordinator reads, skipping sequence values already delivered. S090 maintains a bounded gap buffer and has a gap error path. S091 translates stream events and S092 renders the message list. Test connection loss before receipt, after acceptance, across a sequence gap and after terminal events separately. A display retry must never resubmit an answer.

## Coordination and extensibility

S015 uses Redis lease data and commands. S016 recovers turns, S017 is a worker process entry and S120 covers journaling. The runtime also has a memory coordination implementation. This suggests separating replay and dispatch. It does not demonstrate equivalent cross-database fencing. Keep [our worker](../../apps/api/classroom/worker.py), [jobs](../../apps/api/classroom/storage/jobs.py), [fencing](../../apps/api/classroom/storage/fencing.py), business transactions and graph checkpoints. Exactly one graph worker per database.

Module lifecycle S018 contains environment leases and package operations. Plugin discovery S019 loads executable extensions. S020–021 separate provider specifications from model creation. S022–024 and S108 represent account paths, KB access, file management and auth. Workspace separation depends on runtime identity and grants. Retain Supabase, the authenticated same-origin gateway, server owner filters, SQLite/PostgreSQL portability and Gemini abstraction. Do not add dynamic plugins, upstream auth or credential settings.

## Transfer proposal

Keep existing polling and authoritative API receipts. First adapt sequence-gap tests to stale HTTP responses. Only consider an event stream after measuring a learner-facing latency problem. Require an authenticated, owner-bound cursor, bounded replay, redaction before persistence, expiry, authoritative snapshot reconciliation and withdrawal checks at replay. Never stream hidden reasoning or assessment keys. No transport change is authorized.

S121 builds the start command around line 3537 and instantiates the unified client near 2614. S123 inherits the agent loop. On the persistence side S122 checks for a batch append around 783 and calls append_turn_event around 815. The lifecycle code and the store are separate integration costs. A stream token is never an accepted answer receipt.
