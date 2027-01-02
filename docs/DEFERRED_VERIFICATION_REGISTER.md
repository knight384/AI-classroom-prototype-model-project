# Deferred verification register

## Decision of 16 December 2026

All entries are open and deferred until the Phase 5I handback. The owner prioritized UI/UX before release verification so acceptance will cover the changed candidate. Deferral grants no waiver, account access, payment, publication, enrollment or deployment authority. Production and real pilot remain **NO-GO**. Ordinary dependency checks, security tests and prompt remediation of known serious vulnerabilities continue throughout Phase 5. Escalate serious risks immediately.

## Evidence boundary

PR #29 merged at b97643c001bc01c8fad02d3966a31e9085593281. Hosted workflow 49454990459 recorded 285 backend, 27 standalone and 14 integrated passes (326). The [hardened report](evidence/phase4-hardened.json) preserves afb1fb2bbdf010e4fdee5693f234760c03be066c, archive hash, exact image IDs, non-root API (69 packages) and Linux web (41) checks. The signed 14-case Docker run used fixture API and worker processes and production initialization and web. Count it separately from hosted CI.

[Both candidate records](evidence/phase4-candidates.json) preserve distinct image IDs and rollback to cf69f8f97777666c1cd0445da8741f3b8609b0f3 on 0023_mock_exam_attempts. Encrypted restoration, paused and completed rollback and scoped cleanup passed twice. Both commands exited 1. API scans timed out and web scans recorded ValueError. No vulnerability count is established. The [controller](PHASE_4_CANDIDATE.md) had 37 passing regression tests at f5b0b80. Native recovery failures remain unresolved. Historical evidence cannot certify later builds.

## Open decisions

Status in each row describes the evidence at deferral. After Phase 5, link each decision to an immutable revision, image IDs where relevant, environment, procedure, measured result, failures, reviewer, date and residual risk. Retain failed attempts. Record blocked if an approval is absent. Reopen affected decisions after relevant changes.

| ID | Evidence and status | Why wait / Phase 5 dependency | Procedure and acceptance | Required authorization |
|---|---|---|---|---|
| DV01 | Scout incomplete, diagnostic controller ready | Web dependencies and image contents can change | Review new pins and inventories against the final candidate. Run only the isolated scanner against verified IDs. Require usable reports on both images and cleanup evidence | Reconfirm owner consent, account entitlement and no-cost metadata scope for new inputs |
| DV02 | Findings unknown | Depends on DV01 and dependency changes | Triage every advisory for reachability and fix. Patch serious vulnerabilities, retest, rescan and document remaining risk | Security reviewer and owner risk disposition |
| DV03 | Native init, decrypt and readiness failures, focused pass | Final startup and health profile | Isolate native PostgreSQL, record stage and resource timings with original deadlines. Reproduce and fix or establish bounded cause, then require a clean full recovery selection | Engineering lead approves isolated environment and repeat budget |
| DV04 | Synthetic provider only | Final tutor and agent interaction paths | Run approved synthetic prompts against configured Gemini. Record schema, grounding, failures, usage and limits without payloads | Owner approves credentials, data and cost ceiling |
| DV05 | Signed fixture only | Auth forms and return paths | Test two synthetic Supabase accounts, expiry, recovery, sign-out and ownership denial on approved tenant | Tenant administrator and owner |
| DV06 | Synthetic speech events | Narration and navigation cleanup | On physical Chrome and Edge verify permission, local recognition, interruption, confirmation, audio and fallback without cloud substitution | Device owner and consenting tester |
| DV07 | Educational protocol, Phase 2 acceptance open | Updated lesson, feedback and evidence display | Independent holdout review and two-lesson demonstration. Record errors, corrections and formal educational and Phase 2 disposition | Independent educator and curriculum owner |
| DV08 | Internal threat review only | Gateway, private rendering, withdrawal, capture and storage | Independent review of auth, cross-owner denial, retention, consent and source withdrawal. Remediate and retest findings | Security and privacy leads sign separately |
| DV09 | Engineering checks only | Final themes, controls and motion | Independent keyboard, assistive technology, zoom, contrast and responsive walkthrough. Resolve blockers and sign scope | Accessibility reviewer |
| DV10 | Single synthetic samples | Assets, client requests and service load | Set budgets first. Measure latency percentiles, errors, resource saturation and per-learner cost at approved loads. Record safe ceiling | Operations and budget owner approve isolated load |
| DV11 | Local encrypted drills only | Final artifact, schema and compatibility | Rehearse off-host encrypted restore, key rotation, withdrawal and rollback. Meet agreed RTO/RPO with custody evidence | Operations, key custodian and data owner |
| DV12 | Local worker alert only | Final error paths and health checks | Deliver synthetic alerts to authorized channel, confirm receipt, escalation and recovery within agreed targets | On-call owner and channel administrator |
| DV13 | No pilot admission | Requires reviewed final experience | Review DV01–12, residual risks, cohort, consent, support, withdrawal and stop rules. Require signed controlled pilot plan before any enrollment | Separate owner, privacy, educational and operational approval |
| DV14 | NO-GO | Final release and pilot outcomes | Review all evidence, pilot disposition, rollback plan and signatures. Record explicit dated decision. Any missing gate keeps NO-GO | Owner and accountable release leads. Deployment needs separate authority |

## Handback

At 5I attach a change-to-gate map and an updated immutable artifact manifest. The old scan-only runner pins afb1fb2. Preserve that baseline and review a separate pin for changed inputs before requesting execution. Do not reuse previous metadata approval for a different artifact. Keep one graph worker per database. Never operate on unrelated Docker projects.

## Phase 5I local handback

[Candidate impact for every gate](phase-5i/14_DV01_DV14_CHANGE_TO_GATE_MATRIX.md) · [source inputs](phase-5i/16_FINAL_ARTIFACT_AND_DEPENDENCY_MANIFEST.md) · [owner actions](phase-5i/15_PHASE_4_DEFERRED_VERIFICATION_HANDBACK.md). Local browser measurements and compatible policy rollback do not close any gate. No current image scan, live enrollment, deployment or renewed scanner authorization. Preserve the historical pin. DV01–DV14 remain open.

## Phase 6B scope addendum

All DV01–DV14 remain open. Include [session and recovery changes](phase-6b/PHASE_6B_REPORT.md) in the next independently approved frozen candidate. Recheck proxy, cookie and redirect behavior, role separation, recovery and revocation at the actual edge. Preserve the Phase 4 pin and previous failed evidence. No new scan permission implied.

## Phase 6C evidence update

All DV01–DV14 remain open. The [local restore exercise](phase-6c/20_BACKUP_RESTORATION_AND_DELETION_OBLIGATIONS.md) and [pool test](phase-6c/14_ROW_LEVEL_SECURITY_DESIGN_AND_VERIFICATION.md) do not discharge the Phase 4 handback, managed checks, encrypted restoration, rollback, accessibility, performance or independent review. Require reconciliation before reopening any restored store. Production and real pilot remain NO-GO.

## Phase 6D evidence update

The [local workload](phase-6d/21_BOUNDED_WORKLOAD_VERIFICATION.md) cannot discharge DV01–DV14. Preserve the Phase 4 handback, Phase 5 accessibility and performance checks, 6B managed authentication, 6C privacy, RLS and retention decisions. Require ingress and fleet evidence, independent security and educational review, MFA, global logout, licensing and device checks. Production and real pilot remain NO-GO.
