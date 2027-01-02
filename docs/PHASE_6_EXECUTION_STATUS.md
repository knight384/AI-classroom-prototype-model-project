# Phase 6 execution tracker

## Final subprocess investigation · owner review

The final default signed suite passed 38/38 in 244.583 s with zero skips and exit 0. The separate focused backend run passed 48/49 with zero skips and exit 1. PostgreSQL competing-process claim and restart verification timed out. Phase 6D remains conditionally reviewable only. This section supersedes earlier publication recommendations. Prior runs and decisions below remain historical evidence.

Recommend an owner-authorized diagnostic draft only for independent clean Linux CI. Require a passing PostgreSQL claim and restart check, normal backend and signed suites, and separate opt-in admission evidence before acceptance. Confirm job coverage in CI logs. A default signed pass alone cannot verify the opt-in policy. No publication, policy activation or merge authorized.

The signed rerun requirement was met locally. Worker recovery remains open. Keep 405 backend and 59 standalone historical passes distinct. See the [6D report](phase-6d/PHASE_6D_REPORT.md). No Phase 6E start. One graph worker per database. Preserve 6B and 6C residual requirements, DV01–DV14, deferred Phase 4 and Phase 5 verification, and future Phase 7 and 8 product requirements. Production and real-pilot readiness remain NO-GO.

## 6D PDF acceptance remediation · owner review

The one fresh, uninstrumented signed run returned 37 passed, 1 failed, 0 skipped, exit 1. The invalid PDF passed. The valid PDF missed the original five-second visibility deadline. Keep draft publication on hold. No application, test, dependency, policy or schema change was justified. Earlier figures below remain historical.

[PDF evidence](phase-6d/22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) and [lifecycle timings](phase-6d/23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md). Focused backend 49/49 and admission drill 3/3. No 6E start. Preserve all earlier open gates.

## 6D · local owner review

PR 55 merged at 163f015. Post-merge Foundation 53171507682 passed. [6D engineering report](phase-6d/PHASE_6D_REPORT.md) and [test evidence](phase-6d/22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) cover request pressure, shared job accounting, the real gateway and cooldown. 405 backend, 59 standalone and 36 of 38 signed passed with two PDF timeouts, followed by 3 of 3 isolated library passes. No production policy activation, new migration, external bot service or tenant access. 6E has not begun. Earlier checkpoints below are historical.

## 6C · owner review pending

PR 54 merged. Foundation 53164363890 succeeded on ea72582. The [6C report](phase-6c/PHASE_6C_REPORT.md) records local eligibility, lease and expiry changes. 398 backend, 59 standalone, 38 signed passed, all exit 0. Seven overlapping cases with extra assertions passed separately. The [evidence matrix](phase-6c/23_AUTHORIZATION_SECURITY_REGRESSION_MATRIX.md) keeps operation-specific gaps open. No managed access, rollout or approval. 6D has not started. The sections below are historical.

## 6B · local implementation awaiting review

[Report and inventory](phase-6b/PHASE_6B_REPORT.md) · [test evidence](phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md) · [owner policy](phase-6b/03_AUTHENTICATION_POLICY_AND_OWNER_DECISIONS.md)

**Local signed regression passed. Conditional draft review recommended after owner authorization.** One complete run passed 38/38, exit 0. Both historical failures remain unexplained. No shared root cause or confirmed authentication bypass. Synthetic protected reads returned 401 after logout and 404 for another learner’s document. No application or test correction was justified. Preserve the earlier failures for independent hosted review before merge. Production and real pilot NO-GO. [Evidence](phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#results-of-this-pass). Recovery token isolation and owner denial passed focused checks. Managed enforcement and independent review remain open. No Phase 6C.

Historical bounded pass — **hold draft publication and local regression acceptance**. The original second-login case passed alone and in the complete run. The single fresh signed suite recorded 36 passed, 2 failed, exit 1. The logout UI remained on an active account during speech and the failed-document status missed its deadline. Underlying causes remain unconfirmed. See [bounded failure analysis](phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#final-decision-and-failure-evidence). Recommend separate owner authorization for focused logout and document-status investigation before another release decision. No 6C.

Historical evidence — Closeout complete suites — backend 383 passed (0), standalone 59 passed (0), signed 37 passed and 1 failed (1). The original assessment setup failure did not recur. Signed study-library account switching timed out. Isolated diagnostic passed separately. Both causes remain unresolved. Hold acceptance and draft publication for owner review. Policy targets approved. Recovery isolation corrected. Session invalidation required on rollback. Managed enforcement remains open. No 6C.

Historical entry — Owner authorized local 6B after PR #53. Earlier approval states below are historical. Complete backend 380 passed, signed 38 passed, standalone 54 passed and one setup failure. Isolated diagnostic passed separately. No live tenant or policy change. Await owner review before publication and separate approval before 6C. All release gates open. NO-GO.

## 6A · audit delivered for owner review

Baseline 56ac62482ffaccbe3ce697df1c445249f746cad2 on feature/phase-6-cybersecurity-hardening. No application changes. [Report](phase-6a/PHASE_6A_REPORT.md) · [risks](phase-6a/16_SECURITY_RISK_REGISTER.md) · [verification](phase-6a/17_SECURITY_TESTING_AND_ACCEPTANCE_PLAN.md) · [acceptance criteria](PHASE_6_ACCEPTANCE_CRITERIA.md).

6B awaits owner approval. 6C–6J remain proposed and unstarted in the [roadmap](phase-6a/18_PHASE_6_IMPLEMENTATION_ROADMAP.md). Next decision is the [identity policy handover](phase-6a/19_PHASE_6B_IMPLEMENTATION_HANDOVER.md). Preserve [Phase 5 execution evidence](PHASE_5_EXECUTION_STATUS.md) and [Phase 4 handback](phase-5i/15_PHASE_4_DEFERRED_VERIFICATION_HANDBACK.md). All DV01–DV14 remain open. Production and real pilot NO-GO.
