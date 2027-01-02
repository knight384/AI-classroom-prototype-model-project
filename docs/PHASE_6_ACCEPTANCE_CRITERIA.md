# Phase 6 acceptance criteria

## Final subprocess investigation · owner review

The final default signed suite passed 38/38 in 244.583 s with zero skips and exit 0. The separate focused backend run passed 48/49 with zero skips and exit 1. PostgreSQL competing-process claim and restart verification timed out. Phase 6D remains conditionally reviewable only. This section supersedes earlier publication recommendations. Prior runs and decisions below remain historical evidence.

Recommend an owner-authorized diagnostic draft only for independent clean Linux CI. Require a passing PostgreSQL claim and restart check, normal backend and signed suites, and separate opt-in admission evidence before acceptance. Confirm job coverage in CI logs. A default signed pass alone cannot verify the opt-in policy. No publication, policy activation or merge authorized.

The signed rerun requirement was met locally. Worker recovery remains open. Keep 405 backend and 59 standalone historical passes distinct. See the [6D report](phase-6d/PHASE_6D_REPORT.md). No Phase 6E start. One graph worker per database. Preserve 6B and 6C residual requirements, DV01–DV14, deferred Phase 4 and Phase 5 verification, and future Phase 7 and 8 product requirements. Production and real-pilot readiness remain NO-GO.

## 6D PDF acceptance remediation · owner review

Hold publication. Require both PDF cases and a complete signed pass under original deadlines on a controlled host. The [latest full run](phase-6d/22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) failed the two-page case despite correct state and isolation. Do not count independent probes as full acceptance. No production numerical policy approved. All earlier gates remain.

## Phase 6D review overlay

[Local checks](phase-6d/20_SECURITY_REGRESSION_AND_ABUSE_TEST_MATRIX.md) and [policy proposals](phase-6d/04_RATE_LIMIT_POLICY_AND_OWNER_DECISIONS.md) require separate review. Local limits cannot qualify shared enforcement. Require representative classroom and exam sizing, anonymous ingress provenance, provider safeguards, reserve capacity across dependencies, overload recovery, counter expiry, observability and independent review before acceptance. All earlier open gates remain. Older scheduling statements below are historical.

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
