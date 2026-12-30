# 06 Lesson Continuity And Receipt Reconciliation

F08 is addressed with explicit local-only copy and a fresh authorized read on reload. No local answer cache. Interrupted updates offer a same-ID check, subject to the existing sign-in and access failures. Transient transport errors become 503 and the existing bounded poller backs off. A non-retryable gateway error exposes manual recovery. A retryable failed lesson is fetched again before its existing idempotent retry. Changed permission, receipt or status cancels the mutation.

A pending submit holds a synchronous lock. Unknown outcome retains the original key and body. Checking again reads the owner’s original lesson. A changed lesson, gate, question set, receipt or advanced status blocks resubmission. A still-open matching gate allows the same command. On reload no command is replayed automatically. Scoring and completed snapshots supersede local state. No automatic replacement lesson, new checkpoint or browser grading.
