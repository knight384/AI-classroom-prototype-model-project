# 4E · Internal threat review

| Boundary | Risk and control | Remaining decision |
|---|---|---|
| Browser to gateway | Session substitution and CSRF. Verify claims and write Origin, fixed upstream and escaped text | Recheck redirect and session rotation with disposable live identities |
| API to store | Cross-owner reads and key exposure. Enforce owner predicates, bounded commands and closed-attempt projection | Independent isolation review |
| Upload to worker | Resource exhaustion and untrusted text. Bound input, extraction time, archive content and source references | Container resource and abuse tests |
| Worker to provider | Prompt and private source disclosure. Limit context and disable tracing | Approve region, processor terms and cost limits |
| Queue and checkpoints | Stale writers. Lease generation, memory epoch, source revision and single worker | Distributed graph fencing remains open |
| Exports and backups | Reappearance after withdrawal | Approve deletion ledger, restore rehearsal and expiration policy |

Draft participant notice for review. The platform stores account identity, lessons, answers, tentative observations, uploaded material and derived work, review events, plans and exam attempts. Selected context can reach the configured model provider. Local exports remain under learner control. Clearing learning memory preserves recorded scores. Individual deletion withdraws associated resources where verified. Full erasure and backup deadlines require an approved policy. Provide an approved support contact before enrollment. Jurisdiction, eligibility, consent, retention periods, incident owner and independent security, privacy and [accessibility review](ACCESSIBILITY_REPORT.md) are outstanding.

## Local security correction after PR 28

Confirmed integrity defect, assigned to API maintainers. GeneratedAnswer accepted JSON true as citation 1 because ordinary Pydantic integer fields coerce values. GeneratedNote used the same annotation. Require strict integers 1 through 6 in both contracts and retain per-request evidence length and owner checks. No cross-account access was demonstrated. Fourteen negative cases (boolean, float, string, zero and out-of-range inputs) passed in 0.10 s. Regenerated OpenAPI exposes the note bounds. Regenerated TypeScript had no textual change.

Review the signed classroom API, document intake, tutor and note jobs, adaptive, replay and retention tests alongside the browser gateway tests. These exercise owner filters, bounded parsing, source withdrawal, memory epochs and stale jobs. The system instruction separates excerpts from commands and limits references to retrieved passages. A valid index cannot establish whether an answer is true. Provider behavior, independent isolation testing, log review and policy-based erasure remain open. Do not authorize enrollment based on synthetic verification.

## Post-merge adversarial retest

The first full run passed 283 and failed both private intake cases in 334.39 s, exit 1. Strict citation bounds caused the synthetic provider to raise ValidationError on 99 before the previous length check. The resulting HTTP 500 violated the expected safe 502. Map raw structured validation failures at the note and tutor boundaries to a generic evidence error. Existing provider-specific errors retain their own mapping. An intermediate indentation error stopped local launch before collection and was corrected. The original 99 rejection and replay checks remain. A second control puts an instruction in PDF page one, verifies it appears in JSON data only, then returns a structurally valid 2 when there is only one passage. The signed route must reject this with 502 and expose no instruction text. This tests application enforcement, not live model obedience.
