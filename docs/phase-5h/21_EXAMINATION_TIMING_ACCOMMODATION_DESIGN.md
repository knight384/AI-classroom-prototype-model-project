# Examination timing accommodation design

## Implemented policy v1 · local review

The owner authorized universal adjustment. Every authenticated, eligible mock learner may choose a whole number of minutes before starting. The standard range remains 5–90. Adjusted timing uses 5 through max(90, 10 × policy default). At 15 minutes this gives 150. A test policy with default 20 permits 200. No reason, diagnosis, special entitlement or browser clock enters the decision. Untimed flashcard practice is separate from exam records and requires eligible study cards.

The authenticated GET `/v1/study/mock-exams/timing` supplies the current version, default and computed maximum via the classroom gateway. Setup loads this separately from owned history. A failure prevents new starts while existing attempts can still be resumed. The learner chooses a radio option, reviews the duration, then confirms. Escape returns to Start. Timing begins only on server acceptance.

New UI starts tag **both** standard and adjusted selections with mode and policy version so stale configurations fail in either mode. Legacy untagged standard requests retain the original 5–90 validation, canonical bytes and digest. They confer no extra time. Bump the policy version whenever bounds or defaults change. Exact command replay takes precedence over current-policy validation. Changed input with a reused key conflicts. The authenticated owner transaction saves the selection, snapshot, UTC start and deadline together. Existing answer revisions, expiry and terminal receipts govern both modes. Reload reconciles with the server and never extends time. An unacknowledged start can be retried unchanged or recovered from history.

**No migration.** Revision 0023 already stores JSON setup, timestamps, digest and revision. The new reader handles all three shapes. Existing rows stay untouched. For future rollout, install compatible readers first. Before rollback, stop both tagged start variants and keep compatible readers for historical as well as active rows. Returning directly to a standard-only binary is unsafe. No live rollout or mixed-version rollback rehearsal occurred.

See the [local test ledger](15_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md). H10 implementation and automated adjustment checks are complete. Manual acceptance remains open. The proposal and its earlier failed assessment below document the original decision point.

## Historical record before the timing implementation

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

## Final 5H review · PR 50 baseline

**Owner decision requested before implementation.** Approve a universal pre-start adjustment for mock exams, offered to every authenticated learner who can start that exam. Keep ordinary 5–90 minutes and the 15-minute default. Offer an explicit additional-time mode covering 5–150 whole minutes inclusive before starting. No disability data or staff-only entitlement. Reserve any restricted assessment policy for separate legal and educational review.

[WCAG 2.2 SC 2.2.1](https://www.w3.org/TR/WCAG22/#timing-adjustable) is Level A. The current maximum is six times the default. The adjustment route must reach at least ten times the default and be usable before encountering the limit. A single extra-time preset or equivalent practice alone does not establish this. Alternative mechanisms include disabling timing beforehand or a warning with at least 20 seconds to extend by a simple action at least ten times. This design does neither. No real-time, essential or greater-than-20-hour exception is established. Verify adjustment discoverability and operability for each time limit independently.

### Exact proposed contract delta

1. Keep existing standard POST /v1/study/mock-exams requests and legacy setup serialization byte-compatible. Add an adjusted start variant with the same topics, difficulty, question count, explicit mode `adjusted`, policy version 1 and validated minutes. Reject extra fields, supplied timestamps and invalid ranges. Surface bounds in server-returned setup metadata. Future policy changes must preserve the tenfold maximum or block adjusted starts until reviewed.
2. MockExamSetup currently constrains minutes to 5–90. The start digest hashes its JSON serialization. Do not add defaulted fields to that serialization. Use a tagged adjusted setup and corresponding safe view union. Within the owner transaction resolve existing command and compare normalized original payload before applying the current policy to a new start. Identical retries return the original snapshot and deadline. Changed commands conflict. Never recalculate an existing deadline.
3. MockExamAttempt already stores JSON setup, digest, absolute deadline, revision and submission digest. No DDL proposed. Store adjusted fields only in new adjusted setup JSON. Validate both shapes on every reader. Deploy compatible readers before enabling writes. Old binaries cannot parse the new shape. Disable adjusted creation for rollback and retain compatible readers for active and historical attempts. Rehearse SQLite and PostgreSQL round trips before enabling.
4. Add a pre-start radio group and labeled duration field, final duration confirmation and a separate link to untimed learning practice. Never convert an active attempt. Keep server UTC expiry, answer fencing, reconnect reconciliation, sealed keys and deterministic receipt-based submission identical. Preserve focus, accessible error association and milestone announcements. Test default ×10, 149/150/151, old command replays, stale policy, crash after commit, network loss and clock skew in addition to the matrix above.

No policy, API, schema or attempt behavior changed. H10 remains outstanding.
