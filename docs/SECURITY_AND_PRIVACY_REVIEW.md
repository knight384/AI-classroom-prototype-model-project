# Security and privacy review

The authenticated command path uses a verified subject, owner-filtered reads and writes, Origin validation, fixed trusted upstream routes, bounded input and typed rendering. Exam projections reveal the key only after authorized closure. Document jobs recheck source availability and lease ownership before publishing. Study quotas and configurable retention limit new resources. Clearing classroom memory invalidates epoch-bound derived resources while preserving independent learner content and historical assessments. Local exports and backup copies require a separate retention process. Account and backup erasure approval remains open. [Security controls](SECURITY.md) · [Staging privacy review](PHASE_3H_REPORT.md)

The locked Python audit queried 76 public releases. The three direct transitive parents of orjson 3.13.0 are langgraph-checkpoint-postgres 3.2.1, langgraph-sdk 0.4.14 and langsmith 0.16.3. The SDK calls loads for stream events and error bodies. LangSmith tracing includes loads and dumps. The PostgreSQL saver uses psycopg JSONB. Package installation alone does not demonstrate a learner-controlled path to each vulnerable operation. No direct project import or released-memoryview path was established. Remote SDK and tracing configurations need a separate reachability assessment.

OSV lists key substitution during decoding (4403), serialization heap overflows (4404 and 4406) and a released-memoryview use-after-free (4405). All four match the locked version. PyPI still reported 3.13.0 as latest during the audit. Upgrading a parent while retaining that dependency cannot clear the finding. Replacing the checkpoint serializer would require compatibility and recovery verification against existing checkpoints. Keep production blocked until a compatible fix is tested. [Advisory records](PHASE_3M_REPORT.md)

## Internal review, 15 December 2026

The regenerated API contract contains 57 paths and 77 operations (38 GET, 32 POST, 7 DELETE). The 44 study paths are the largest review surface. Four lesson paths, three account paths, a topic path and five health paths complete the inventory. This is the FastAPI surface only. Recheck the web auth callback, gateway and session cookies separately. Review external rate limits, redirect behavior and administrative access in staging.

| Data | Enforcement reviewed | Outstanding decision |
|---|---|---|
| Identity, browser sessions | Fixed backend origin, bounded gateway bodies, mutation Origin check, bearer verification and owner predicates | Real session revocation, recovery and redirect configuration |
| Assessments, history and tentative memory | Server grading, epoch invalidation, command receipts and owner reads | History retention, access and legal erasure |
| Private files, tutor, notes, cards and diagrams | Owner-bound retrieval and citation resolution, leased publication and source withdrawal | Derived copy inventory, verified deletion deadlines and processor terms |
| Plans, review events and exams | Revision checks, separate recall evidence, timed snapshots and closed-result projection | Records policy and timing accommodations |
| Voice, local exports and operational data | Explicit browser capture, user-controlled downloads and bounded HTTP event fields | Device behavior, incident response, export custody and log retention |
| Backups | Disposable encrypted restore with a synthetic receipt | Independent durable ledger, historical expiry and key lifecycle |

The Phase 3 dependency observations below are historical. Consult the [dependency review](DEPENDENCY_SECURITY_REPORT.md) for the current fork and open independent checks. No privacy or legal approval is implied.
