# Phase 6 acceptance criteria

## Phase 6C review overlay

Use the [local engineering report](phase-6c/PHASE_6C_REPORT.md) and [coverage matrix](phase-6c/23_AUTHORIZATION_SECURITY_REGRESSION_MATRIX.md). Review local controls separately from acceptance. Require outstanding per-operation negatives and lifecycle evidence, non-owner grant validation, approved privacy periods, fresh proof, restore reconciliation and independent review. Disposable RLS evidence is not deployment approval. Earlier scheduling statements below are historical. All previous unresolved gates remain open.

## Phase 6B review overlay

Local implementation authorized. [Verification record](phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md) supersedes pre-6B scheduling statements below. Acceptance remains open until the historical signed and standalone intermittent failures are resolved or explicitly dispositioned, browser and tenant evidence is reviewed, approved targets are independently verified and [remaining identity checks](phase-6b/19_MANAGED_PROVIDER_VERIFICATION_AND_OUTSTANDING_RISKS.md) are completed. No operational MFA, immediate JWT revocation, OWASP certification or production authorization inferred. 6C has not started.

**Local signed regression passed. Conditional draft review recommended after owner authorization.** One complete run passed 38/38, exit 0. Both historical failures remain unexplained. No shared root cause or confirmed authentication bypass. Synthetic protected reads returned 401 after logout and 404 for another learner’s document. No application or test correction was justified. Preserve the earlier failures for independent hosted review before merge. Production and real pilot NO-GO. [Evidence](phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#results-of-this-pass). Recovery token isolation and owner denial passed focused checks. Managed enforcement and independent review remain open. No Phase 6C.

Historical bounded pass — **hold draft publication and local regression acceptance**. The original second-login case passed alone and in the complete run. The single fresh signed suite recorded 36 passed, 2 failed, exit 1. The logout UI remained on an active account during speech and the failed-document status missed its deadline. Underlying causes remain unconfirmed. See [bounded failure analysis](phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#final-decision-and-failure-evidence). Recommend separate owner authorization for focused logout and document-status investigation before another release decision. No 6C.

Historical evidence — Closeout complete suites — backend 383 passed (0), standalone 59 passed (0), signed 37 passed and 1 failed (1). The original assessment setup failure did not recur. Signed study-library account switching timed out. Isolated diagnostic passed separately. Both causes remain unresolved. Hold acceptance and draft publication for owner review.

| 6B control | Disposition |
|---|---|
| JWT, rotation, key outage | Local synthetic evidence. Managed claim continuity and rotation open |
| Cookie lifecycle and recovery | Synthetic checks. Provider replay, multi-device races and intermediaries open |
| Exam continuity | Signed interruption and result restoration passed. Physical device evidence open |
| Rollback | Local incompatibility confirmed. Require session transition and operational rehearsal |
| 15 min JWT, 30 min application idle, 12 h absolute | Approved targets. Actual enforcement unverified |
| Logout | Local withdrawal tested. Separate global design approved, managed revocation unverified |
| MFA and sensitive operations | Mandatory privileged MFA, optional accessible learner MFA and fresh verification approved. Live assurance blocked |

Audit delivery is distinct from verified implementation and independent security acceptance. Use the [milestone entry and exit table](phase-6a/18_PHASE_6_IMPLEMENTATION_ROADMAP.md) and [traceability](phase-6a/15_OWASP_REQUIREMENTS_TRACEABILITY_MATRIX.md) rather than duplicate requirements.

* Audit exit requires baseline and control evidence, trust boundaries, risk and test mapping, documented failures, decision owners and review. Pending owner decision.
* Implementation exit requires approved scope, reproducible bounded tests, positive and negative cases, exact failure and skip accounting, rollback and no weakened authorization or educational invariants. No later phase accepted.
* Security acceptance requires an approved verification baseline, requirement-level disposition, frozen artifacts, independent review, verified remediation and explicit risk decisions. Missing evidence stays open. No self-certification.
* Preserve [Phase 5 thresholds](PHASE_5_ACCEPTANCE_CRITERIA.md), [all DV entries](DEFERRED_VERIFICATION_REGISTER.md) and [handback](phase-5i/15_PHASE_4_DEFERRED_VERIFICATION_HANDBACK.md). No local pass grants permission to operate publicly, enroll learners or use live services. One graph worker per database.

Production and real-pilot readiness remain NO-GO.
