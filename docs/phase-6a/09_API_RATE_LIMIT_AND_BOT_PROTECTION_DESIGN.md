# API abuse and fair-use design

**R02, R05, R10.** A/storage/commands.py counts owner idempotency rows over 60 seconds, default 30 in A/config.py. Queue policy defaults to 20 per owner. A/http/main.py initializes two upload and two tutor slots per process. A/http/bounds.py caps non-upload /v1 POST and DELETE bodies at 16,384 bytes. The web route also bounds request and response streams. These controls cover specific operations. They do not establish a distributed request ceiling or tenant-wide cost control.

| Traffic | Proposed key and action |
|---|---|
| Login, signup and recovery | Provider controls plus trusted client network and short-lived keyed account surrogate. Generic outcomes, progressive delay, prevent attacker-triggered permanent lockout |
| Unauthenticated and invalid requests | Early connection, size, duration and malformed-request limits. Strip untrusted forwarding headers at ingress |
| Ordinary authenticated reads | Owner and route-class buckets with global concurrency reserve for account, receipt and recovery reads |
| Upload and processing | Owner byte, document, parser-slot and queued-work reservations. Release on terminal failure according to actual consumption |
| AI and expensive exports | Owner and global weighted reservations before queue admission. Deduplicate by command and reconcile actual cost |
| Polling and assessment | Coalesce duplicate reads and honor retry hints. Preserve timely answer submission, reconciliation and accessibility workflows |

Origin validation is separate from rate accounting. Track permitted site budgets separately from caller identity. Consider a managed edge WAF only after privacy and cost review. Prefer transactional SQL counters initially for durable commands. Compare an atomic shared counter service only after load evidence. Do not rely on process memory across replicas. Fail closed for new costly work during limiter outages while protecting accepted receipts.

Set limits from approved synthetic workload distributions, peak synchronized classes, shared campus networks, accessible interaction time, provider caps and cost ceiling. Run shadow counts, measure false positives and tail latency, approve versioned configuration and rollback. Return 429 with bounded Retry-After where appropriate. Offer an accessible nonvisual alternative to any risk-based challenge. Test clock boundaries, races, replay, refill and shared networks. No production numbers approved.
