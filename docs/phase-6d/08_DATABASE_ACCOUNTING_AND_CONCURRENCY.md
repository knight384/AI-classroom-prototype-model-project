# 08 Database Accounting And Concurrency

## Shared enforcement and owner decision

storage/capacity.py counts queued and running rows for the locked owner. Classroom commands use it with the current configuration. Optional study checks cover study.py, tutor_jobs.py, note_jobs.py, visuals.py and card_generation.py before a new job commits. Inactive and replay checks remain in repositories. SQLite serializes writes at database level. PostgreSQL locks the affected learner. Neither admits a fleet-wide rate from an in-memory sum.

The process test starts two independent database clients at a barrier against one slot. It checks single admission, one queue denial, reopening, identical receipt, changed content conflict, peer independence, owner deletion and successful reuse of the denied command. No restart of an external tenant or distributed API gateway is implied.

## Proposal only

Existing rows cannot represent failed requests, anonymous counters, global quotas or metered settlement. Before any fleet enforcement approve a bounded aggregate table keyed by policy version, fixed lane, trusted opaque subject scope and window. Require uniqueness, nonnegative counts, bounded expiry index and a hard partition cap, including anonymous overflow. Serialize global then owner rows in deterministic order. Use database time and one transaction. Keep jobs authoritative. Separate metered reservations need unique command and owner, checked units and terminal state. No high-cardinality path labels.

Review migration, credential scoping, hot rows, SQLite busy behavior and privacy first. Shadow with synthetic traffic, compare totals, exercise crashes and rollback, then require explicit cutover. On rollback stop writers, drain settlements and preserve active jobs. Do not discard accounting until obligations expire. No migration created.
