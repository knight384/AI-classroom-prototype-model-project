# 01 Existing Api Abuse Protection Baseline

## Verified starting point

The independent outputs checkout was clean on feature/phase-6-cybersecurity-hardening. HEAD, main and origin/main matched 163f0154d9bd932c12c17d1a15f108856a269cca. The remote feature tracking ref was one merge behind. GitHub confirmed [merged PR 55](https://github.com/knight384/AI-classroom-prototype-model-project/pull/55), successful Foundation runs 53170325029 and 53170353993 on b26a3ca and [post-merge 53171507682](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/53171507682). Historical CLI transport errors are separate from workflow outcomes.

## Reconciliation with [6A](../phase-6a/09_API_RATE_LIMIT_AND_BOT_PROTECTION_DESIGN.md)

| Layer | Observed control and gap |
|---|---|
| Next gateway | Allowlisted paths, same-origin mutations, session verification, bounded streams, 16 KiB commands, 2 MiB upload and 8 or 30 second abort. A browser-only check cannot protect direct FastAPI |
| Identity | Origin and field checks, opt-in development signup, five-second web auth fetch, three-second API auth timeout, recovery separation and key lookup safeguards. Provider quotas unverified |
| FastAPI | Streaming body bound, two upload and two shared tutor/note slots per process. AccountError busy paths lacked the Retry-After hint used by JobError |
| Business database | Classroom command ledger counts the owner's previous 60 seconds, default 30. Queue counts all queued and running jobs, default 20, but only classroom acceptance and retry called that check. Study job creation used resource-specific controls |
| Study | Per learner defaults of 20 documents, 40 MiB and 200 upload and generation receipts in their applicable paths. Storage caps do not bound HTTP polling |
| Worker | Leased jobs, generation fences, backoff base 2 seconds up to 60 and default concurrency one. Exactly one graph worker per database. External deadlines and deployment limits remain separate |

No evidence of an incident. The absence of uniform enforcement is an engineering finding. No production numerical policy was approved.
