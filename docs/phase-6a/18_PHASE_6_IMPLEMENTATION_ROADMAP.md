# Phase 6 implementation roadmap

Proposed sequence, one owner decision at each boundary. Each exit needs a versioned test record, residual-risk owner and failure evidence. [Acceptance policy](../PHASE_6_ACCEPTANCE_CRITERIA.md) is authoritative.

| Phase | Entry | Work and exit evidence |
|---|---|---|
| 6A Security baseline and threat modeling | Clean #52 merge and local audit authority | Reconcile 80 operations, risks, tests, official sources and limitations. Owner reviews this package |
| 6B Authentication and session hardening | Explicit approval plus selected tenant and revocation policy | All cases in [handover](19_PHASE_6B_IMPLEMENTATION_HANDOVER.md) pass locally. Report managed checks separately |
| 6C Authorization, privacy and database security | Stable subject contract and approved retention categories | Every private resource family denies cross-owner actions. Verify closure, export, deletion and role isolation in both engines |
| 6D Rate limiting, bot defense and API protection | Agreed identity keys, traffic profiles and fair-use objectives | Simulated parallel and replayed commands respect approved counters. Accepted submissions remain recoverable under limits |
| 6E Secure uploads and malware protection | Owner and capacity controls plus approved scanner policy | No publication while pending, stale, rejected or unavailable. Demonstrate cancellation and cleanup |
| 6F Archive, decompression and resource exhaustion protection | 6E intake contract and platform resource policy | Tiny boundary fixtures, timeout, quota and cleanup cases pass on supported hosts. Block unsupported execution paths |
| 6G AI inference security and usage quotas | 6C source lifetime, 6D ledger and 6F parser boundaries | Simulated retries, parallelism, source deletion and restart stay inside approved budget with zero stale publications |
| 6H Infrastructure, dependencies and secrets hardening | Reviewed runtime requirements and authorized artifact freeze | Reconcile installed dependencies, SBOM and digests. Test role separation and rotation. Require fresh scan approval before any external operation |
| 6I Monitoring, auditing and incident response | Agreed event schema and deployment roles | Redaction fixtures show zero sensitive markers, loss detection works and local incident rehearsal meets approved objectives |
| 6J Security regression and comprehensive acceptance | Candidate frozen, prior risks assigned, applicable fixes verified | Complete mapped evidence, no unresolved release-blocking findings, independent review and explicit owner disposition. No automatic release |

Define redaction and dependency provenance at the start of each authorized change. Reuse one admission ledger interface across 6D/E/G, one withdrawal contract across 6C/E/G and a shared resource envelope across 6E/F. Keep independent acceptance for each. Reconcile the web dependency discrepancy before trusting new browser evidence. Never combine auth hardening with an unapproved migration or live tenant change.
