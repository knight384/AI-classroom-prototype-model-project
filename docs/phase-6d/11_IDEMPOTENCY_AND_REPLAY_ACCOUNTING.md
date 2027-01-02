# 11 Idempotency And Replay Accounting

| Event | Attempt ledger when injected | Authoritative ledger |
|---|---|---|
| First valid request | One expiring HTTP event | Owner lock, validate and insert job plus command atomically |
| Same authorized command and fingerprint | Another bounded attempt | Existing receipt even when queue full, no second job |
| Altered payload | Attempt charged | Reject conflict. Never replace accepted work |
| Queue full or transaction error | Release in-flight permit | No partial document, receipt or consumed slot |
| Restart | Process window starts empty | Durable rows and terminal receipts survive |
| Cancellation | Unwind releases permit | Accepted work persists unless authorized cancellation or source withdrawal applies |

Application idempotency is not unlimited network access. The study process test checks deletion frees capacity and the previously denied key is reusable. test_jobs covers competing commands and checkpoint recovery. An accepted response lost to a client must be reconciled under the original account and key. Never blindly submit a second assessment.
