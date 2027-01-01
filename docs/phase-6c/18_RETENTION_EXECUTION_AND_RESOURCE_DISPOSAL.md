# 18 Retention Execution And Resource Disposal

## Execution and disposition

Previously a due sweep required an empty running-task set. A controlled busy worker missed the next sweep. Now the single loop checks a monotonic due time after probing even with active tasks, at most once per 60-second interval. The interval is a scheduling opportunity, not a disposal SLA. Document-only workers remain restricted. Keep one graph worker per database.

Eligible queries are bounded. Recheck owner and cutoff under the write lock, use normal source withdrawal and invalidate outstanding generations. Only internal cutoff-based deletion and generation expiry may continue maintenance on inactive accounts. No request field selects this exception. Zero windows disable their categories.

In test_retention_partial_failure_and_batch, two owners have 22 expired conversations. The second deletion raises an availability failure. The oldest is already gone. Subsequent counts 21 → 1 → 0 → 0 demonstrate independent commits, a 20-row batch and safe replay on both engines. test_retention_batch_rechecks_and_restarts covers cutoff changes. Busy-worker evidence uses a controlled clock, not sustained load. A persistently failing head item or blocked database can still delay later work. Track oldest age, error counts and last success without content. Require backlog and heartbeat load tests before enabling. Logical removal does not attest erasure from journals or backups.
