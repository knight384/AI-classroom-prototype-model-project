# Phase 6B · engineering review

**Conditional draft review recommended. Publication requires explicit owner approval. Production and real pilot NO-GO.**

Before modification, feature/phase-6-cybersecurity-hardening, local main, origin/main and a read-only remote main lookup agreed at e0d726bcb07cd858a8ccf2cf68d311a0b9aa2976. Tree clean. The development branch was one merge commit ahead of its feature tracking ref. [PR #53](https://github.com/knight384/AI-classroom-prototype-model-project/pull/53) merged with both verify checks successful. [Foundation 53120347144](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/53120347144) succeeded for this SHA. DeepTutor was clean at 37d9d984683e014a17c01751baf391dbe2933eec and was not modified.

### Current owner checkpoint

**Local signed regression passed. Conditional draft review recommended after owner authorization.** One complete run passed 38/38, exit 0. Both historical failures remain unexplained. No shared root cause or confirmed authentication bypass. Synthetic protected reads returned 401 after logout and 404 for another learner’s document. No application or test correction was justified. Preserve the earlier failures for independent hosted review before merge. Production and real pilot NO-GO.

No application or repository test edits in this pass. Passive observations, controlled response ordering and the local comparison lived outside Git. The [logout assessment](09_LOGOUT_AND_REVOCATION_SECURITY.md#targeted-logout-investigation) and [timing and regression evidence](16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#results-of-this-pass) distinguish observed behavior from historical uncertainty. The complete 46-path inventory and proposed PowerShell staging commands below remain unchanged and require fresh owner authorization. Suggested message for the whole pending implementation — `fix: isolate recovery credentials and harden learner session continuity`. Do not claim an intermittent failure was fixed.

### Previous bounded checkpoint

Final bounded pass — **hold draft publication and local regression acceptance**. The original second-login case passed alone and in the complete run. The single fresh signed suite recorded 36 passed, 2 failed, exit 1. The logout UI remained on an active account during speech and the failed-document status missed its deadline. Underlying causes remain unconfirmed. See [bounded failure analysis](16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#final-decision-and-failure-evidence). Recommend separate owner authorization for focused logout and document-status investigation before another release decision.

Targeted signed case 1 passed, focused browser security 19 passed, API authentication 25 passed with one PostgreSQL skip subsequently passed separately. All focused exits 0. No application or repository test changes in this pass. The same 46-path inventory, literal PowerShell path list and commit suggestion below remain proposals only. No staging or publication. Production and real pilot remain NO-GO.

### Previous closeout evidence

Closeout complete suites — backend 383 passed (0), standalone 59 passed (0), signed 37 passed and 1 failed (1). The original assessment setup failure did not recur. Signed study-library account switching timed out. Isolated diagnostic passed separately. Both causes remain unresolved. Hold acceptance and draft publication for owner review.

See [regressions and setup evidence](16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md). The PR #53 deletion-focus fix is unchanged. The confirmed recovery defect allowed a reset token to be selected by changing the mode. Distinct reset cookie names and ordinary-session checks now protect account, workspace, confirmation, gateway and direct API access. Password replacement clears recovery state and requires fresh same-subject login before entering the account. Signup uses staged credentials. Added malformed chunk rejection and local cleanup on logout exceptions. Tests include copied bearer denial, callback reuse, marker cleanup, repeated login cycles and API claim checks.

[Approved policy](03_AUTHENTICATION_POLICY_AND_OWNER_DECISIONS.md) remains distinct from enforcement. No managed session settings, global termination, live MFA, general step-up or independent acceptance. See [managed gates](19_MANAGED_PROVIDER_VERIFICATION_AND_OUTSTANDING_RISKS.md) and [rollback](20_ROLLBACK_AND_RECOVERY_PLAN.md). The previous reader cannot consume new sessions and can still select a legacy cookie. Require explicit invalidation, clearance and fresh login before rollback. [6C handover](22_PHASE_6C_IMPLEMENTATION_HANDOVER.md) is documentation only. All release gates remain open.

### Initial disposition before remediation (historical)

* Implemented and tested locally — token subject and key outage checks, staged PKCE installation, session-bound reset proof, browser cookie generations, local logout on returned provider failure, exam proxy coverage, expired save denial and restoration of server exam data. See 04–11.
* Incompletely verified — real claim availability, same-generation refresh ordering, provider outage behavior, legacy migration and privacy under browser storage eviction. No confirmed live breach. The synthetic delayed-cookie test demonstrates the inactive-generation mechanism, not universal race freedom.
* Local regression — 380 backend and 38 signed passed. Standalone 54 passed, 1 failed before expiry interaction. Isolated diagnostic passed, underlying failed request unresolved. Preserve the full failure. See 16 for individual stages and initial failures, 17 for measurements and [screenshot manifest](SCREENSHOT_MANIFEST.md) for image hashes.
* Design only — MFA and higher assurance verification, global sign-out, distributed abuse defenses and managed session durations. Tenant verification blocked pending separate permission. No live Supabase, model or other paid calls, new dependencies, schema or lockfile changes.
* Owner decisions — review policy alternatives in 03, whether to allow draft review with the standalone failure, managed testing scope and compatibility policy. Require independent hosted confirmation before merging. Rollback requires session transition review, not a blind revert. Do not start 6C without approval.
* Suggested commit after review — `fix: isolate refreshed sessions and harden recovery and exam reauthentication`.

All DV01–DV14, [Phase 4 handback](../phase-5i/15_PHASE_4_DEFERRED_VERIFICATION_HANDBACK.md), [Phase 5 criteria](../PHASE_5_ACCEPTANCE_CRITERIA.md), physical devices, independent educational and accessibility review and qualified rights approvals remain open. Seven original tutors and five inactive external collections retained. One graph worker per database.

### Complete changed-file inventory

46 paths, all unstaged. Retains the original 44 plus two server page guards.

- [apps/api/classroom/auth.py](../../apps/api/classroom/auth.py)
- [apps/api/tests/test_auth.py](../../apps/api/tests/test_auth.py)
- [apps/web/src/app/(workspace)/layout.tsx](../../apps/web/src/app/%28workspace%29/layout.tsx)
- [apps/web/src/app/account/page.tsx](../../apps/web/src/app/account/page.tsx)
- [apps/web/src/app/api/classroom/[...segments]/route.ts](../../apps/web/src/app/api/classroom/[...segments]/route.ts)
- [apps/web/src/app/auth/[mode]/page.tsx](../../apps/web/src/app/auth/[mode]/page.tsx)
- [apps/web/src/app/auth/actions.ts](../../apps/web/src/app/auth/actions.ts)
- [apps/web/src/app/auth/callback/[purpose]/route.ts](../../apps/web/src/app/auth/callback/[purpose]/route.ts)
- [apps/web/src/components/auth-form.tsx](../../apps/web/src/components/auth-form.tsx)
- [apps/web/src/components/workspace/mock-exams.tsx](../../apps/web/src/components/workspace/mock-exams.tsx)
- [apps/web/src/components/workspace/shell.tsx](../../apps/web/src/components/workspace/shell.tsx)
- [apps/web/src/lib/auth-policy.ts](../../apps/web/src/lib/auth-policy.ts)
- [apps/web/src/lib/auth-server.ts](../../apps/web/src/lib/auth-server.ts)
- [apps/web/src/lib/supabase.ts](../../apps/web/src/lib/supabase.ts)
- [apps/web/src/proxy.ts](../../apps/web/src/proxy.ts)
- [apps/web/tests/browser/provider.mjs](../../apps/web/tests/browser/provider.mjs)
- [apps/web/tests/browser/session.spec.ts](../../apps/web/tests/browser/session.spec.ts)
- [apps/web/tests/integration/mock-exams.spec.ts](../../apps/web/tests/integration/mock-exams.spec.ts)
- [docs/DEFERRED_VERIFICATION_REGISTER.md](../DEFERRED_VERIFICATION_REGISTER.md)
- [docs/PHASE_6_ACCEPTANCE_CRITERIA.md](../PHASE_6_ACCEPTANCE_CRITERIA.md)
- [docs/PHASE_6_EXECUTION_STATUS.md](../PHASE_6_EXECUTION_STATUS.md)
- [docs/phase-6a/16_SECURITY_RISK_REGISTER.md](../phase-6a/16_SECURITY_RISK_REGISTER.md)
- [docs/phase-6b/01_EXISTING_AUTHENTICATION_BASELINE.md](01_EXISTING_AUTHENTICATION_BASELINE.md)
- [docs/phase-6b/02_AUTHENTICATION_AND_SESSION_SECURITY_ARCHITECTURE.md](02_AUTHENTICATION_AND_SESSION_SECURITY_ARCHITECTURE.md)
- [docs/phase-6b/03_AUTHENTICATION_POLICY_AND_OWNER_DECISIONS.md](03_AUTHENTICATION_POLICY_AND_OWNER_DECISIONS.md)
- [docs/phase-6b/04_JWT_VERIFICATION_AND_SIGNING_KEY_LIFECYCLE.md](04_JWT_VERIFICATION_AND_SIGNING_KEY_LIFECYCLE.md)
- [docs/phase-6b/05_SESSION_COOKIE_SECURITY.md](05_SESSION_COOKIE_SECURITY.md)
- [docs/phase-6b/06_SESSION_LIFECYCLE_AND_STATE_TRANSITIONS.md](06_SESSION_LIFECYCLE_AND_STATE_TRANSITIONS.md)
- [docs/phase-6b/07_CONCURRENT_REFRESH_AND_ACCOUNT_SWITCHING.md](07_CONCURRENT_REFRESH_AND_ACCOUNT_SWITCHING.md)
- [docs/phase-6b/08_SESSION_EXPIRATION_AND_EDUCATIONAL_CONTINUITY.md](08_SESSION_EXPIRATION_AND_EDUCATIONAL_CONTINUITY.md)
- [docs/phase-6b/09_LOGOUT_AND_REVOCATION_SECURITY.md](09_LOGOUT_AND_REVOCATION_SECURITY.md)
- [docs/phase-6b/10_ACCOUNT_RECOVERY_AND_CALLBACK_SECURITY.md](10_ACCOUNT_RECOVERY_AND_CALLBACK_SECURITY.md)
- [docs/phase-6b/11_CSRF_AND_TRUSTED_ORIGIN_PROTECTION.md](11_CSRF_AND_TRUSTED_ORIGIN_PROTECTION.md)
- [docs/phase-6b/12_MFA_AND_PRIVILEGED_ACCESS_POLICY.md](12_MFA_AND_PRIVILEGED_ACCESS_POLICY.md)
- [docs/phase-6b/13_AUTHENTICATION_ABUSE_AND_ENUMERATION_SAFEGUARDS.md](13_AUTHENTICATION_ABUSE_AND_ENUMERATION_SAFEGUARDS.md)
- [docs/phase-6b/14_CREDENTIAL_REDACTION_AND_DATA_PROTECTION.md](14_CREDENTIAL_REDACTION_AND_DATA_PROTECTION.md)
- [docs/phase-6b/15_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md](15_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md)
- [docs/phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md](16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md)
- [docs/phase-6b/17_PERFORMANCE_AND_RESOURCE_VERIFICATION.md](17_PERFORMANCE_AND_RESOURCE_VERIFICATION.md)
- [docs/phase-6b/18_OWASP_REQUIREMENT_TRACEABILITY_MATRIX.md](18_OWASP_REQUIREMENT_TRACEABILITY_MATRIX.md)
- [docs/phase-6b/19_MANAGED_PROVIDER_VERIFICATION_AND_OUTSTANDING_RISKS.md](19_MANAGED_PROVIDER_VERIFICATION_AND_OUTSTANDING_RISKS.md)
- [docs/phase-6b/20_ROLLBACK_AND_RECOVERY_PLAN.md](20_ROLLBACK_AND_RECOVERY_PLAN.md)
- [docs/phase-6b/21_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md](21_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md)
- [docs/phase-6b/22_PHASE_6C_IMPLEMENTATION_HANDOVER.md](22_PHASE_6C_IMPLEMENTATION_HANDOVER.md)
- [docs/phase-6b/PHASE_6B_REPORT.md](PHASE_6B_REPORT.md)
- [docs/phase-6b/SCREENSHOT_MANIFEST.md](SCREENSHOT_MANIFEST.md)

## Proposed PowerShell staging commands for later owner authorization

Run only from the project root after approval and fresh review of these paths. Suggested commit message — `fix: isolate recovery credentials and harden learner session continuity`.

```powershell
if ((git rev-parse HEAD) -ne 'e0d726bcb07cd858a8ccf2cf68d311a0b9aa2976' -or (git branch --show-current) -ne 'feature/phase-6-cybersecurity-hardening') { throw 'Review baseline first' }
git diff --cached --quiet
if ($LASTEXITCODE) { throw 'Review index first' }
$paths = @(
  'apps/api/classroom/auth.py'
  'apps/api/tests/test_auth.py'
  'apps/web/src/app/(workspace)/layout.tsx'
  'apps/web/src/app/account/page.tsx'
  'apps/web/src/app/api/classroom/[...segments]/route.ts'
  'apps/web/src/app/auth/[mode]/page.tsx'
  'apps/web/src/app/auth/actions.ts'
  'apps/web/src/app/auth/callback/[purpose]/route.ts'
  'apps/web/src/components/auth-form.tsx'
  'apps/web/src/components/workspace/mock-exams.tsx'
  'apps/web/src/components/workspace/shell.tsx'
  'apps/web/src/lib/auth-policy.ts'
  'apps/web/src/lib/auth-server.ts'
  'apps/web/src/lib/supabase.ts'
  'apps/web/src/proxy.ts'
  'apps/web/tests/browser/provider.mjs'
  'apps/web/tests/browser/session.spec.ts'
  'apps/web/tests/integration/mock-exams.spec.ts'
  'docs/DEFERRED_VERIFICATION_REGISTER.md'
  'docs/PHASE_6_ACCEPTANCE_CRITERIA.md'
  'docs/PHASE_6_EXECUTION_STATUS.md'
  'docs/phase-6a/16_SECURITY_RISK_REGISTER.md'
  'docs/phase-6b/01_EXISTING_AUTHENTICATION_BASELINE.md'
  'docs/phase-6b/02_AUTHENTICATION_AND_SESSION_SECURITY_ARCHITECTURE.md'
  'docs/phase-6b/03_AUTHENTICATION_POLICY_AND_OWNER_DECISIONS.md'
  'docs/phase-6b/04_JWT_VERIFICATION_AND_SIGNING_KEY_LIFECYCLE.md'
  'docs/phase-6b/05_SESSION_COOKIE_SECURITY.md'
  'docs/phase-6b/06_SESSION_LIFECYCLE_AND_STATE_TRANSITIONS.md'
  'docs/phase-6b/07_CONCURRENT_REFRESH_AND_ACCOUNT_SWITCHING.md'
  'docs/phase-6b/08_SESSION_EXPIRATION_AND_EDUCATIONAL_CONTINUITY.md'
  'docs/phase-6b/09_LOGOUT_AND_REVOCATION_SECURITY.md'
  'docs/phase-6b/10_ACCOUNT_RECOVERY_AND_CALLBACK_SECURITY.md'
  'docs/phase-6b/11_CSRF_AND_TRUSTED_ORIGIN_PROTECTION.md'
  'docs/phase-6b/12_MFA_AND_PRIVILEGED_ACCESS_POLICY.md'
  'docs/phase-6b/13_AUTHENTICATION_ABUSE_AND_ENUMERATION_SAFEGUARDS.md'
  'docs/phase-6b/14_CREDENTIAL_REDACTION_AND_DATA_PROTECTION.md'
  'docs/phase-6b/15_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md'
  'docs/phase-6b/16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md'
  'docs/phase-6b/17_PERFORMANCE_AND_RESOURCE_VERIFICATION.md'
  'docs/phase-6b/18_OWASP_REQUIREMENT_TRACEABILITY_MATRIX.md'
  'docs/phase-6b/19_MANAGED_PROVIDER_VERIFICATION_AND_OUTSTANDING_RISKS.md'
  'docs/phase-6b/20_ROLLBACK_AND_RECOVERY_PLAN.md'
  'docs/phase-6b/21_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md'
  'docs/phase-6b/22_PHASE_6C_IMPLEMENTATION_HANDOVER.md'
  'docs/phase-6b/PHASE_6B_REPORT.md'
  'docs/phase-6b/SCREENSHOT_MANIFEST.md'
)
git --literal-pathspecs add -- $paths
if ($LASTEXITCODE) { throw 'Review staging failure' }
git diff --cached --check
git diff --cached --stat
git diff --cached --name-only
```
