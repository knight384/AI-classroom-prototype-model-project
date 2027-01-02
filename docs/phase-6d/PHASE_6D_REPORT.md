# Phase 6D Report

## Final subprocess investigation · owner review

The final default signed suite passed 38/38 in 244.583 s with zero skips and exit 0. The separate focused backend run passed 48/49 with zero skips and exit 1. PostgreSQL competing-process claim and restart verification timed out. Phase 6D remains conditionally reviewable only. This section supersedes earlier publication recommendations. Prior runs and decisions below remain historical evidence.

The largest measured pre-parse interval was pypdf import (221.6–1315.5 ms), compared with 16.4–109.6 ms in PDF handling. All three paired signed probes passed. Startup variability also occurred without application services. The prior failures cannot be attributed to admission, disk, scheduler or a particular host service. No application, dependency, configuration or test correction justified. Preserve isolation and original limits.

Recommend an owner-authorized diagnostic draft only for independent clean Linux CI. Require a passing PostgreSQL claim and restart check, normal backend and signed suites, and separate opt-in admission evidence before acceptance. Confirm job coverage in CI logs. A default signed pass alone cannot verify the opt-in policy. No publication, policy activation or merge authorized.

See the [process measurements](23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md), [run ledger](22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) and [security matrix](20_SECURITY_REGRESSION_AND_ABUSE_TEST_MATRIX.md).

The inventory and proposed literal PowerShell staging list below cover all 55 paths. This pass changes only reports 20, 22, 23, 27, this report and the Phase 6 execution and acceptance trackers. Temporary diagnostic scripts and logs remain outside the repository. No staging performed.

## 6D PDF acceptance remediation · owner review

The one fresh, uninstrumented signed run returned 37 passed, 1 failed, 0 skipped, exit 1. The invalid PDF passed. The valid PDF missed the original five-second visibility deadline. Keep draft publication on hold. No application, test, dependency, policy or schema change was justified. Earlier figures below remain historical.

See the [complete timing table](23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md), [failure record](22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md), [security checks](20_SECURITY_REGRESSION_AND_ABUSE_TEST_MATRIX.md) and [production decision proposals](04_RATE_LIMIT_POLICY_AND_OWNER_DECISIONS.md). The 55-file inventory and proposed PowerShell commands below remain accurate. No staging authorized. The existing commit subject is a proposal for after acceptance.

The bounded probes reproduced late presentation with both the archived backend and the candidate. The latest uninstrumented valid job alone took 5.432 seconds. The matched probes show substantial child startup and pre-parse delay. No evidence isolates the original host or implicates admission. Keep the five-second test. Next review a controlled Windows parser-startup profile against an equivalent clean runner, with scheduling, import and I/O breakdown, before considering any change. Do not remove process isolation or extend the parser or UI deadlines. No 6E implementation. All earlier release gates remain open.

## Owner review · no deployment

[Baseline](01_EXISTING_API_ABUSE_PROTECTION_BASELINE.md) verified at 163f015 on feature/phase-6-cybersecurity-hardening. [All 80 API operations](02_API_TRAFFIC_AND_RESOURCE_CLASSIFICATION.md) retain authenticated ownership and existing catalog or probe exceptions. [Architecture](03_RATE_LIMITING_ARCHITECTURE.md) separates optional local request pressure from durable job reservations. Local verification is not production enforcement.

### Changes and decision

* New fixed-lane rolling windows and concurrent permits are injectable at FastAPI composition. Authenticated keys use the verified UUID, untrusted forwarding fields are ignored, and attempts are distinct from accepted commands. No new production defaults. See [identity](05_TRUSTED_INGRESS_AND_IDENTITY_KEYS.md) and [algorithm choice](06_RATE_LIMIT_ALGORITHM_EVALUATION.md).
* Existing classroom controls remain on. An injected policy extends the existing owner queue check to durable study admission after replay. No duplicate job counters or new schema. See [contract](07_SHARED_ADMISSION_CONTROL_CONTRACT.md), [SQL and migration proposal](08_DATABASE_ACCOUNTING_AND_CONCURRENCY.md) and [replay](11_IDEMPOTENCY_AND_REPLAY_ACCOUNTING.md).
* Existing busy errors now provide positive retry guidance. The gateway validates hints and the library retains the upload and prevents immediate keyboard resubmission. See [errors](13_HTTP_429_AND_API_ERROR_CONTRACTS.md), [accessibility](14_FRONTEND_COOLDOWN_AND_ACCESSIBILITY.md), [polling](15_POLLING_AND_REQUEST_LIFECYCLE.md) and [five captures](SCREENSHOT_MANIFEST.md).
* [Authentication](09_AUTHENTICATION_ABUSE_AND_BOT_PROTECTION.md) remains provider-dependent. The surrogate check is offline only. [Fairness](10_SHARED_NETWORK_AND_LEARNER_FAIRNESS.md), [essential traffic](12_ESSENTIAL_OPERATIONS_AND_EXAMINATION_SAFEGUARDS.md), [dependency failure](16_LIMITER_FAILURE_AND_RECOVERY.md), [counter lifetime](17_COUNTER_RETENTION_AND_RESOURCE_DISPOSAL.md) and [minimal diagnostics](19_PRIVACY_SAFE_DIAGNOSTICS.md) have bounded evidence. No promise of fleet-wide fairness, instant revocation or successful submission during actual database failure.

### Results and limits

[Complete runs and failures](22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) — 405 backend, 59 standalone and 36 of 38 signed passed. Two PDF checks failed when terminal states took 6.270 and 11.755 seconds. Three isolated library cases passed. The full run remains failed and the deeper cause remains unresolved. Three distinct signed admission scenarios passed across the initial and corrected runs. Seven focused auth cases passed including the new generic recovery response case. See the [30-case crosswalk](20_SECURITY_REGRESSION_AND_ABUSE_TEST_MATRIX.md).

[Bounded workload](21_BOUNDED_WORKLOAD_VERIFICATION.md) admitted all 16 peer requests, denied eight intended excess polls and committed eight distinct uploads for 16 requests. [Performance](23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) found upload median 70.048 → 75.488 ms and static compressed JavaScript +1,053 bytes. Small noisy samples cannot establish production targets. [OWASP sources](24_OWASP_REQUIREMENT_TRACEABILITY_MATRIX.md), [rollback](25_ROLLBACK_AND_OUTSTANDING_SECURITY_REQUIREMENTS.md) and [skill and engineering checks](26_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md) bound this review.

Recommend reviewing the [decision matrix](04_RATE_LIMIT_POLICY_AND_OWNER_DECISIONS.md) before activation. No numerical deployment policy, shared counter migration, WAF, CAPTCHA, external tenant or paid service authorized. [Later contracts](18_UPLOAD_PROCESSING_AND_INFERENCE_ADMISSION_HANDOFF.md) and [6E handover](27_PHASE_6E_IMPLEMENTATION_HANDOVER.md) are design only. No later phase started.

Keep DV01–DV14, Phase 4 handback, Phase 5 performance and accessibility, authentication, managed MFA and global logout, RLS, retention, distributed fencing, independent security and educational reviews, artwork, voice and external character rights open. One graph worker per database. Production and real pilot NO-GO.

## Exact proposed staging inventory

55 files including 22 implementation, test and generated files, 29 phase documents and four updated registers. No staging or publication performed. Only after explicit owner authorization, from outputs, review the listed contents before running these commands.

```powershell
if ((git rev-parse HEAD) -ne '163f0154d9bd932c12c17d1a15f108856a269cca') { throw 'Unexpected revision' }
if ((git branch --show-current) -ne 'feature/phase-6-cybersecurity-hardening') { throw 'Unexpected branch' }
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { throw 'Review existing index first' }
$paths = @(
  'apps/api/classroom/admission.py'
  'apps/api/classroom/http/account.py'
  'apps/api/classroom/http/main.py'
  'apps/api/classroom/storage/capacity.py'
  'apps/api/classroom/storage/card_generation.py'
  'apps/api/classroom/storage/commands.py'
  'apps/api/classroom/storage/jobs.py'
  'apps/api/classroom/storage/note_jobs.py'
  'apps/api/classroom/storage/study.py'
  'apps/api/classroom/storage/tutor_jobs.py'
  'apps/api/classroom/storage/visuals.py'
  'apps/api/openapi.json'
  'apps/api/tests/browser_server.py'
  'apps/api/tests/test_admission.py'
  'apps/web/src/app/api/classroom/[...segments]/route.ts'
  'apps/web/src/components/workspace/study-library.tsx'
  'apps/web/src/lib/classroom-api.ts'
  'apps/web/src/lib/study-api.ts'
  'apps/web/src/types/api.generated.ts'
  'apps/web/tests/browser/auth.spec.ts'
  'apps/web/tests/browser/provider.mjs'
  'apps/web/tests/integration/admission.spec.ts'
  'docs/DEFERRED_VERIFICATION_REGISTER.md'
  'docs/PHASE_6_ACCEPTANCE_CRITERIA.md'
  'docs/PHASE_6_EXECUTION_STATUS.md'
  'docs/phase-6a/16_SECURITY_RISK_REGISTER.md'
  'docs/phase-6d/01_EXISTING_API_ABUSE_PROTECTION_BASELINE.md'
  'docs/phase-6d/02_API_TRAFFIC_AND_RESOURCE_CLASSIFICATION.md'
  'docs/phase-6d/03_RATE_LIMITING_ARCHITECTURE.md'
  'docs/phase-6d/04_RATE_LIMIT_POLICY_AND_OWNER_DECISIONS.md'
  'docs/phase-6d/05_TRUSTED_INGRESS_AND_IDENTITY_KEYS.md'
  'docs/phase-6d/06_RATE_LIMIT_ALGORITHM_EVALUATION.md'
  'docs/phase-6d/07_SHARED_ADMISSION_CONTROL_CONTRACT.md'
  'docs/phase-6d/08_DATABASE_ACCOUNTING_AND_CONCURRENCY.md'
  'docs/phase-6d/09_AUTHENTICATION_ABUSE_AND_BOT_PROTECTION.md'
  'docs/phase-6d/10_SHARED_NETWORK_AND_LEARNER_FAIRNESS.md'
  'docs/phase-6d/11_IDEMPOTENCY_AND_REPLAY_ACCOUNTING.md'
  'docs/phase-6d/12_ESSENTIAL_OPERATIONS_AND_EXAMINATION_SAFEGUARDS.md'
  'docs/phase-6d/13_HTTP_429_AND_API_ERROR_CONTRACTS.md'
  'docs/phase-6d/14_FRONTEND_COOLDOWN_AND_ACCESSIBILITY.md'
  'docs/phase-6d/15_POLLING_AND_REQUEST_LIFECYCLE.md'
  'docs/phase-6d/16_LIMITER_FAILURE_AND_RECOVERY.md'
  'docs/phase-6d/17_COUNTER_RETENTION_AND_RESOURCE_DISPOSAL.md'
  'docs/phase-6d/18_UPLOAD_PROCESSING_AND_INFERENCE_ADMISSION_HANDOFF.md'
  'docs/phase-6d/19_PRIVACY_SAFE_DIAGNOSTICS.md'
  'docs/phase-6d/20_SECURITY_REGRESSION_AND_ABUSE_TEST_MATRIX.md'
  'docs/phase-6d/21_BOUNDED_WORKLOAD_VERIFICATION.md'
  'docs/phase-6d/22_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md'
  'docs/phase-6d/23_PERFORMANCE_AND_RESOURCE_VERIFICATION.md'
  'docs/phase-6d/24_OWASP_REQUIREMENT_TRACEABILITY_MATRIX.md'
  'docs/phase-6d/25_ROLLBACK_AND_OUTSTANDING_SECURITY_REQUIREMENTS.md'
  'docs/phase-6d/26_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md'
  'docs/phase-6d/27_PHASE_6E_IMPLEMENTATION_HANDOVER.md'
  'docs/phase-6d/PHASE_6D_REPORT.md'
  'docs/phase-6d/SCREENSHOT_MANIFEST.md'
)
git --literal-pathspecs add -- $paths
if ($LASTEXITCODE -ne 0) { throw 'Review staging error' }
git diff --cached --check
git diff --cached --stat
git diff --cached
```

Suggested commit — feat: add opt-in classroom admission controls and accessible upload cooldowns

Hold draft publication pending owner disposition of the two full-run failures. Review with the original evidence and require a clean controlled integration run before acceptance. No automatic publication or merge.
