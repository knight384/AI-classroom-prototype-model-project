# Continuity and presentation

present(role, state, selected) is a pure render-time projection. The authenticated session must supply its own selection. It returns only role, state and optional guide ID. A missing selection uses role defaults in this projection. Live legacy lessons remain unchanged. Unknown ID, missing pack, error, unavailable status or active assessment gives role-only text. Reject unknown roles. The label includes the canonical role and readable state.

The caller owns all state transitions. Preview locally, Apply replaces the session choice, Cancel discards the preview, reset removes the override. Clear on logout or account switch. No saved preference. On change invalidate playback generation, stop audio, discard stale callbacks and preserve focus. A pending reply keeps its actual role.

Preserve learner, lesson, progress, gate, checkpoint, memory epoch, misconception history, receipts, answers, exam snapshot and expiry, FSRS schedule, notes, unsent work, authorized sources, revisions and withdrawals. Never regenerate or resubmit because a profile changed.

Treat state as descriptive only. Listening requires explicit microphone activity, speaking requires matching playback, pending requires a request and feedback requires released evidence. Announce meaningful transitions once. Keep text usable without portraits, sound or motion. Session lifecycle and assistive technology verification belong to future UI work.
