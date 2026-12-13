# Phase 4 release decision

**NO-GO for pilot and production.** The assessed baseline is 21fee01a90513dd1688a7aee2065e3f843534122 on Windows, 2026-12-13. Reviewers below are accountable roles proposed for assignment. Unassigned roles cannot sign off. No published release artifact is approved.

| Gate | Status | Evidence and owner action |
|---|---|---|
| Dependencies and regression | In progress | Backend lead must validate the replacement, rollback and both suites. [4A](PHASE_4A_REPORT.md) |
| Live Gemini, Supabase, physical voice | Blocked | Owner must authorize projects and limits. Device tester must observe actual capture and playback. [4B](PHASE_4B_REPORT.md) |
| Container startup, monitoring, restoration, rollback | Blocked | Operations must provide a working isolated engine, recover both stores and demonstrate alerts. [4C](PHASE_4C_REPORT.md) |
| Reviewed curriculum, formal Phase 2 and educational quality | Awaiting approval | Independent educator must check keys and live adaptation. [4D](PHASE_4D_REPORT.md) |
| Security, privacy, account and backup erasure, accessibility | Blocked | Independent reviewers must resolve the threat register, consent, retention, deletion and access barriers. [4E](PHASE_4E_REPORT.md) |
| Capacity, budget, worker fencing | Blocked | Operations must verify single-worker guard and measure an approved load envelope. Distributed writers prohibited. [4F](PHASE_4F_REPORT.md) |
| Feature scope and pilot | Awaiting approval | Owner must decide podcast, OCR and advanced card scope before approving any cohort. Video deferred. [4G](PHASE_4G_REPORT.md) |
| Release and incident ownership | Blocked | Owner must assign escalation roles and approve a specific tested build after all gates close. [4H](PHASE_4H_REPORT.md) |
