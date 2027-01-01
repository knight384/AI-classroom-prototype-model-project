# 17 Data Retention Policy And Owner Decisions

## Decisions pending

All durations below are proposals, not active rules or legal determinations. The three study day windows and pending generation hour window default to zero, disabling scheduled expiry, not deleting immediately. Keep defaults until explicit approval. Proposed backup rotation B means discard by 30 days after snapshot creation with reconciliation on every restore. Restrict and document exceptional holds separately.

| Category | Proposed trigger and duration | Purpose, exception and consequence | Dependencies and backup |
|---|---|---|---|
| Originals | 30 days after ready | Reprocessing window, hold failed appeals. Later recovery may require upload | Requires separation from live text first, B |
| Extracted pages | 365 days inactive or earlier withdrawal | Preserve study continuity, warn active courses. Citations may break | Recheck usage, cascade withdrawal, B |
| Conversations | 90 days inactive | Context continuity, allow explicit preservation. History lost | Fence turns and excerpts, B |
| Notes and cards | While account active, review after 365 days inactive | Retain authored learning and FSRS, warn before deletion. Source withdrawal overrides generated availability | Review descendants, B |
| Exams and receipts | 180 days after completion | Disputes and replay, hold unresolved appeals. Loss of historical analysis | Close attempts and replay window first, B |
| Learner memory | Clear on request, review after 180 days inactive | Personalization, avoid stale inference. Keep separate assessment records | Epoch, derived drafts and checkpoints, B |
| Extraction scratch | Remove immediately on finish, abandoned within 24 hours | Retry from original, exclude live leases. Extra processing possible | Sweep orphans, no backup |
| Failed or abandoned jobs | Review pending at 24 hours, purge payload after 7 days terminal | Support retry, exempt live claims. Preserve minimal receipts for replay | Fence jobs before disposal, B for business rows |
| Logs | 14 days after event | Incident diagnosis, documented incident hold. Less forensic history | Redact upstream, no duplicate archives |
| Export bundles | 24 hours after completion or immediate cancellation | Limit exposure, allow regeneration only after fresh proof | Revoke access and remove staging, no backup |
| Recovery snapshots | B | Limit exposure versus recovery horizon, holds isolated | Preserve suppression ledger beyond last affected copy |

Do not map these directly to existing timestamps. Some proposals require new activity fields, notices and independent deletion semantics. Require owner, privacy and educational review, dry-run counts and tested recovery first.
