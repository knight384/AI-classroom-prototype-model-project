# Examination timing accommodation design

**Proposal for later review only.** The owner authorized design, not implementation. [H10](02_WCAG_22_REQUIREMENT_TRACEABILITY_MATRIX.md) remains outstanding. Existing setup still accepts 5–90 minutes, default 15. The server enforces a continuous deadline. The [earlier outline](10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY.md) remains historical evidence.

## Decision requested

Approve a universally available pre-start adjustment for eligible mock examinations. For the 15-minute default offer at least 150 minutes as an accessible choice, explicitly separate from the ordinary 5–90 selector. Derive the supported range from the default for each policy version. Verify that the range reaches ten times that default before enabling the policy. This targets the adjustment option in [WCAG 2.2.1](https://www.w3.org/TR/WCAG22/#timing-adjustable). No essential timing exception is assumed. Restricting adjustments to a subset of learners would require a separate accessibility decision.

- **Standard mock.** Keep current presets, explicit start, sealed questions, continuous timer and no assistance during a timed attempt.
- **Adjusted mock.** Offer extra time before the clock starts with the same content, grading, disclosure, expiry and replay protections. Explain exact duration, continuous clock and submission rules before confirmation. Do not require disclosure of disability.
- **Untimed practice.** Where permitted by curriculum, use the separate practice route. No timed result, timed receipt or conversion of an active mock. Practice is not the basis for claiming timed accessibility.

## Authority and recovery

1. Resolve learner from authenticated session. Backend returns eligible modes, defaults, bounds and policy version for the owned setup. Proposed universal eligibility covers all authorized participants in supported mocks. Any institutional exception needs explicit policy, trusted grants, expiry, appeal and privacy review. No browser eligibility flag or medical details.
2. Accept mode, bounded duration choice, expected policy version and existing start command. Reject unknown modes, stale policy on new starts, out-of-range choices and supplied deadlines. Scope replay by owner and command, compare normalized setup including mode and duration, return the original attempt on exact replay and conflict on changed input. Never reissue time after a lost acknowledgement.
3. In one transaction freeze authorized policy version, effective duration, server UTC start and deadline with snapshot and revision. Check ownership on every operation. Never derive extra time from local clocks, reload, guide changes, multiple tabs, process restart or offline duration. Reconcile from server on reconnect. If offline, distinguish pending work from acknowledged answers.
4. Serialize answer, submit and expiry decisions on the attempt revision. At or beyond deadline finalize using accepted answers only, even if the client still shows time. Preserve deterministic grading of the fixed snapshot, terminal result, submitted command and receipt replay. Reject competing writes and resolve uncertain submission by reading authoritative state. Do not expose keys or hints early. Policy changes apply to future attempts only. No client extension endpoint.

## Proposed changes and rollout

- Backend: extend MockExamSetup and safe view in classroom/storage/mock_exams.py and authenticated HTTP contracts. Centralize duration validation, keep existing expiry and grading semantics. Regenerate OpenAPI and frontend types. Review any new policy endpoint and gateway allowlist separately.
- Storage: inspect 0023_mock_exam_attempts and existing setup serialization first. Reuse stored deadline and revision. If setup cannot durably round-trip version and mode, add an incremental additive migration for policy version, mode and effective duration. Read legacy records as standard with their original deadlines and replay semantics. Test SQLite and PostgreSQL upgrades, mixed readers and rollback. Disable new adjusted starts first during rollback and retain compatible readers until active attempts finish.
- Frontend: show ordinary and additional time controls with persistent instructions, labeled values, accessible validation, confirmation and explicit practice navigation. Use server remaining time for display, resync on resume, preserve keyboard focus, avoid per-second speech and announce meaningful thresholds and terminal receipt once.

## Implementation gate and tests

Review policy and data handling first, then implement backend and migration if needed, contract and UI, then release only after independent review. Test 5, 15, 90, adjusted 150, changed defaults, invalid values, forged mode, stale policy, cross-account requests, duplicate starts and expiry boundary on either side. Exercise subprocess restart, multi-tab updates, offline recovery, clock tampering, concurrent submission and identical scores for identical accepted answers under both modes. Verify no extra time or second receipt on retries.

Require signed keyboard and touch tests, 200% and 400% zoom, reduced motion, actual screen-reader checks on desktop and mobile, understandable duration before start and an equivalent submission path. Recheck no timed hints, owner leakage or practice misclassification. Record independent accessibility findings before reconsidering H10. No present acceptance or DV09 closure.
