# Security baseline · 56ac624

Local defensive review of the PR #52 merge. Source references throughout use repository-relative paths. A = apps/api/classroom, W = apps/web/src, T = apps/api/tests. For example, A/auth.py resolves to apps/api/classroom/auth.py. A line number refers to the merged revision. The [register](16_SECURITY_RISK_REGISTER.md) supplies evidence keys for the threat model and traceability matrix.

| Boundary | Disposition | Evidence and limit |
|---|---|---|
| Authentication | Implemented locally, tenant unverified | A/auth.py:106–142, T/test_auth.py. Signature, claims and account binding. No live lifecycle proof |
| Browser mediation | Implemented, edge partial | W/app/api/classroom/[...segments]/route.ts:78–175, W/lib/supabase.ts:53. Origin, constrained target, HTTP-only cookies. No production ingress evidence |
| Ownership | Implemented at application level | A/http/classroom.py, A/storage/jobs.py:20, A/storage/study_originals.py:42. No RLS policy located in apps/api/migrations |
| Limits | Partial | A/config.py:27–63, A/storage/commands.py:252, A/http/bounds.py. Local and stored caps have different units. No common distributed abuse or spend ledger found |
| Documents | Implemented bounds, partial confinement | A/study_extract.py, A/study_office.py, T/test_study_office.py. No dedicated malware verdict service evidenced |
| AI and education | Implemented structural controls, semantic accuracy unverified | A/tutor.py, A/workflow/graph.py, A/domain/assessment.py. Independent review required |
| Operations | Partial | infra/staging, .github/workflows/foundation.yml, A/observability.py. Final scans, role grants, alert delivery and recovery unverified |
| General archive expansion, custom password database, external character packs | Not applicable to active design | A/document_processing.py, W/app/auth/actions.ts, apps/web/next.config.ts. Office packages do require archive controls |

Missing means no implementation located within reviewed scope. Unverified includes managed settings and deployed infrastructure. No claim of exploitability, penetration testing or certification. Preserve [student data rules](../SECURITY.md), [deferred register](../DEFERRED_VERIFICATION_REGISTER.md) and [5I integrity evidence](../phase-5i/11_SECURITY_AND_EDUCATIONAL_INTEGRITY.md).
