# 12 Multi Agent And Background Job Security

Teacher explanations feed Classmate and Quiz Master through the existing graph. Tracker receives bounded assessment evidence. Agent output never supplies a new owner. A receipt identifies accepted work, not permission to fetch another learner's results.

| Stage | Check and residual obligation |
|---|---|
| Admission and claim | Active owner lock and scoped command, bounded queue, durable generation and expiry. Claim is scheduling, not authorization to read content |
| Processing | Context-local lease, owner and live parent checks. No caller-controlled worker selection |
| Renewal and completion | Added kind and lesson equality to the existing SQL predicate, including IS NULL for jobs without a lesson. Wrong generation, worker, owner or expired lease fails |
| Publication | Verify locked learner status and epoch where applicable, recheck parent/source, update within transaction. Cleanup remains possible for inactive accounts |
| Cancellation and retry | Withdrawal invalidates dependent commands. Internal retry can reclaim a lease. A public cancel endpoint is not implied |
| Recovery | Respect replay receipts and checkpoints. Account disablement can prevent publication without undoing upstream work already sent |

The original regression failed on a wrong-kind renewal. This was an internal contract gap, not evidence of public lease forgery. New checks cover mismatched kind, lesson, generation and owner for renew and finish plus disabled mid-document publication. Operational admission fairness, upstream cost limits and multiple-worker safety are separate gates.
