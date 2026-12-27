# 01 · Phase 5 architecture decisions

Design baseline for owner review. Existing [master requirements](../PHASE_5_MASTER_REQUIREMENTS.md) and [acceptance gates](../PHASE_5_ACCEPTANCE_CRITERIA.md) remain binding. These are implementation decisions, not shipped features.

| Decision | Authority and flow | Failure policy |
|---|---|---|
| Keep the application boundary | Next App Router → same-origin gateway → typed FastAPI → application services → SQLite or PostgreSQL. Supabase identity verified server-side | Preserve Origin validation, trusted backend and owner checks. Never trust an owner field from a component |
| Separate view and command | Server reads supply initial authorized data. Client islands handle selection, focus and media. Existing polling reconciles receipts | Scope state to account and resource generation. Ignore late responses, discard private state on logout, no global private cache |
| Retain the classroom | LangGraph owns progress, interrupts and checkpoints. One graph worker per database. Existing durable queue owns generation | Use existing idempotency, bounded calls, retry policy and fenced completion. No parallel graph runtime or second state machine |
| Separate style from roles | A character teaches across modes through presentation and scaffolding. Canonical agents own instructional and assessment acts | No persona changes to grading, source scope, memory, FSRS or timers |
| Measure before change | E1 offline ranking harness outside runtime. E2 benchmark, E3 conditional BM25 | No dependency additions, upstream imports, production rank changes or vector infrastructure by default |
| Preserve page routes | Adapt shared controls before migrating each task. Use local panels for reading, selection and board | Original deep links and safe back navigation remain. No speculative dashboard aggregate API |

## Conflict resolution

The earlier alternate role map sets default presenters only. All seven may guide study. They cannot become the grading authority. The earlier 5A audit covered entry states, so capture missing populated baselines before each affected change. Treat F03 and F04 as first tasks in their owning slices, with shared prerequisites in 5B. Restoration means authenticated status replay, never an implied guarantee that unsent local text was saved.

Any additive contract needs separate approval, versioned DTOs, generated TypeScript, gateway allowlisting, backward-compatible migration and negative tests on both databases. Disable new writes before rollback. Never restore revoked evidence. Preserve deployment, recovery and privacy controls.
