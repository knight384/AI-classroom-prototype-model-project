# 04 Rate Limit Policy And Owner Decisions

## Decisions before enforcement

No new production number is authorized. These are proposed next **local qualification** points derived from the small observations in 21 and 23. Require representative class size, examination concurrency, arrival distribution, accessible retry testing and provider constraints before selecting deployment settings. The 24 calls were compressed into a burst, not a real minute of demand.

| Owner decision | Proposed next test and consequence |
|---|---|
| Sustained and burst | Keep 24 attempts in rolling 60 s per ordinary lane as the control and compare 48. The first allowed 24 and denied eight surplus polls. Legitimate 1 Hz status for a minute would exceed either. Compare 60 and 90 for poll traffic before rollout |
| Shared classroom | Four concurrent peers passed. Compare 8 peers, 8 concurrent per class and 192 events per minute to allow 8 × 24. The measured 128 aggregate permits fewer than six full bursts |
| Authentication and anonymous | The two-in-five-second simulation blocked the third alias. It would also block legitimate correction. Use it only as a negative control. Evaluate progressive wait after 3 versus 5 failures in a minute with a separate recovery allowance, independent of network grouping. No tenant or mail changes |
| Generation and uploads | Keep existing production defaults. One slot proved atomic contention, one upload per four seconds denied immediate follow-up. Compare two concurrent uploads and a larger burst before any activation. Distinguish retries from committed work |
| Exams, sessions, receipts, withdrawal | Keep independent bounded lanes. The drill used 120 per minute per owner in each non-upload class, 240 aggregate, 16 simultaneous. This demonstrated separation only. Require autosave and reauthentication traces before sizing. Investigate separating start from final submit |
| Global and expiry | 128 events per lane and 8 simultaneous in the matched experiment. Expire at the exact monotonic boundary. Choose per-process versus shared rollout, memory cap and cooldown tolerance. A full local pool returns unavailable |
| Durable controls | Decide whether to enable the shared owner job check for all study admissions. Before general use approve a reserved submission path and assess the schema proposal in 08 |

A disabled opt-in guard leaves the historical controls alone. Enabling arbitrary limits can lock out a shared class, delay reconciliation and waste an exam opportunity. Review false denials before enforcement.

## Proposed production starting values for review only

These are unapproved design candidates, not configuration. Burst means the maximum in the stated rolling window unless concurrency is specified. Require a measured pilot simulation with real class size and access needs before adoption. Treat unknown forwarded identities as one bounded aggregate. Trust network metadata only after a verified proxy strips caller headers. Roll back by draining writers and removing the injected policy, preserving all job and receipt rows. Never reset deadlines or replay accepted work.

| Class and proposed dimension | Proposed boundary | Evidence and fairness | Trusted ingress and shared state needed | Outage and rollback |
|---|---|---|---|---|
| Anonymous invalid traffic per trusted network | 120/min, investigate above 30/10 s | Current synthetic tests use a single anonymous lane. No campus sizing evidence. Use the short threshold for observation only | Canonicalized edge network plus shared aggregate, no raw labels | Bound at ingress, avoid blocking authenticated users. Revert edge policy separately |
| Authentication failures per short-lived surrogate | 5/min progressive delay, recovery 3/15 min separately | Two in five seconds blocked legitimate correction in simulation. Proposed increases need provider validation. No permanent locks | Trusted edge plus shared expiring keyed counts reconciled with provider | Generic transient failure, preserve signout and independent recovery. Restore provider-reviewed defaults |
| Ordinary reads and mutations per learner | 48 reads/min, 24 writes/min | 24 compressed requests passed, no evidence for all editors. Avoid charging network peers | Verified UUID plus shared lane accounting | Deny uncertain costly writes, bounded status access. Roll back after drain |
| Polling per learner | 90/min and 10/5 s | One-second library polling may exceed the tested 24. Multiple tabs require validation | Verified subject, separate status class | Pause and reconcile, no automatic writes. Revert cadence guidance independently |
| Upload and generation per learner | 6 uploads/min, 2 concurrent, 6 new generations/min | Second immediate upload denied in the drill. Existing process slots are not per-user sizing evidence | Trusted subject, durable owner cap, active leases and ingress byte limits | Reject new costly work if uncertain. Keep accepted jobs |
| Exams, session, receipts and withdrawal | 120/min per owner per class, 16 concurrent per class as a test ceiling | Both modes survived the upload drill. Separate final submit from starts before rollout | Shared reserve plus real connection headroom and session controls | Use isolated bounded access and fail safely if storage unavailable. Keep original receipts |
| Aggregate capacity | Start simulation at 8 learners × 24 attempts/min, 8 concurrent ordinary handlers | Four synchronized peers passed. 192/min is not a defensible whole-campus cap | Per deployment cell, distributed partition, size independently of campus addresses | Reject excess with temporary unavailability. Drain and restore prior topology |

If a design point would override an existing control, retain the existing control until separate review. No new schema, service, production number or paid integration authorized.
