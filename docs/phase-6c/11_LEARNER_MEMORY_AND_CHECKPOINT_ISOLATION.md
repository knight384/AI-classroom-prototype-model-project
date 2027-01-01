# 11 Learner Memory And Checkpoint Isolation

Memory.advance_epoch removes observations, clears applicable assessment feedback, removes retained quiz learner content, invalidates active lessons, withdraws dependent batches and checklists, and flags outstanding lesson checkpoints for cleanup. It does not erase all completed grades and history. A completed result is not a fresh personalization grant.

The application resolves owned lessons before using private thread configuration. Browser IDs cannot select a checkpoint directly. Keep graph storage distinct from business receipts. New concurrent tests tag two synthetic teacher responses and check downstream prompts exclude the other tag, both markers reach their own prompts, histories remain distinct and each owner can reopen its result. See test_application, test_jobs and test_classroom_workflow for wrong ownership, replay, stale epochs and restart. Distributed checkpoint fencing remains open. Exactly one graph worker per database.
