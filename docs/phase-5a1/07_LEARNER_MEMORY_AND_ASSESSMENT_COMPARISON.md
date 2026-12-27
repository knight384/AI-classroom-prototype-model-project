# 07 · Memory and assessment

## Upstream evidence

- L1, S062. The trace module appends events as daily JSONL by surface with local locking. A complete raw archive increases retention and erasure obligations.
- L2, S063–066 and S118. Per-surface Markdown documents contain curated material. Consolidation uses reference extraction, metadata and update runs. refs_in_span_l2 and its L3 counterpart constrain candidate references. A syntactically permitted reference can still support an incorrect inference.
- L3, S063–064. Recent, profile, scope and preferences slots synthesize across surfaces. MemoryStore can concatenate them. S066 includes undo and cancellation. A stale undo or derived summary must never restore erased history. S060 group memory and S061 partner access have different audiences.
- S069–074. Learning uses compute_mastery and a knowledge-type interval sequence. grade_answer includes normalized comparison and numeric equivalence. Practice separately records historical mistakes, review intervals, ease, streak and lapses. Again sets a ten-minute fraction of a day, Hard scales the interval and Easy boosts it. These are distinct from our FSRS state. Source inspection does not establish their relative learning efficacy.

## Map to existing evidence

| Local authority | Candidate read-only presentation | Prohibited inference |
|---|---|---|
| [Assessment storage](../../apps/api/classroom/storage/assessment.py) and accepted answers | Link a released result to its original question, attempt and rubric outcome | Treat a tutor reply or character feedback as a grade |
| [Memory repository](../../apps/api/classroom/storage/memory.py) and epoch | Show the observed error, tentative interpretation, source and last eligible retest separately | Convert a summary into verified knowledge |
| [Adaptation](../../apps/api/classroom/storage/adaptation.py) | Explain why a concept is revisited using available evidence | Promise mastery from a single correct response |
| [Revision](../../apps/api/classroom/storage/revision.py) and FSRS | Distinguish self-reported ratings, due dates and authoritative results | Resolve a misconception based solely on a card rating |

## Proposed inspectable memory

Start with a read-only drill-down from a weak concept to existing permitted history. Distinguish observation, tentative inference, retest evidence and schedule. Use current projections and IDs where available. If the response lacks evidence links, record a contract gap instead of joining private data in the browser. No new trace archive, schema, provider call or learner model is justified yet.

Each read must revalidate owner, current epoch and withdrawal policy. Clearing memory must make the old inference and any derived views unavailable, while independently retained classroom history follows its existing policy. A deleted source cannot be recovered by search, summary, stale tab, rollback, undo or queued job. Test two owners, clear during read and generation, new evidence after clear, retest replay, repeated review attempts and time-zone changes. Use signed synthetic tests and separate independent educational assessment. Keep exactly one graph worker per database.

S126-S128 anchor the practice handler, mastery computation and memory operations. In our [commands](../../apps/api/classroom/storage/commands.py), a CommandReceipt tracks submission and replay. The accepted business result remains authoritative across LangGraph resume. A paused checkpoint is orchestration state, never a second grade or an independent memory fact. On restore reconcile withdrawals before reads. Never reconstruct erased inferences from checkpoint history.
