# Implementation backlog

## Foundation status

- F1 implemented. The independent repo, application skeletons, version locks and local verification workflow are in place.
- F2 implemented. Health endpoints, migration scaffold and restart-recovery experiment are available. See the phase report for both database results.
- F3 smoke script implemented. Live provider execution is blocked until a Gemini API key is configured.

Phase 1 is published as draft PR #1. Push and PR CI passed. Final acceptance, independent review, and live Gemini remain deferred under the owner's approved development exception. See [Phase 1 report](PHASE_1_REPORT.md).

| ID | Depends on | Deliverable and check |
| --- | --- | --- |
| F1 | Design review | Confirm isolated project Git root, scaffold web/API, setup uv/npm pins, CI, formatting, lint and type checks. Clean checkout resolves and builds with lockfiles. |
| F2 | F1 | Typed settings, minimal liveness/readiness, local DB paths, migrations and saver lifecycle. Reopen a paused synthetic graph on SQLite and Postgres and resume with the same thread. |
| F3 | F1 | Google adapter capability spike. Verify model discovery, text and structured response with synthetic prompts, error classification and usage. Record credential-dependent gaps. |
| 2A | F2 and approved exception | Implement and test the typed provider abstraction and Gemini adapter. Offline verification and the pending live gate are recorded in the [Phase 2A report](PHASE_2A_REPORT.md). |
| 2B | 2A and approved exception | Implement versioned lesson DTOs, four independent role agents, deterministic assessment and output validation. See the [Phase 2B report](PHASE_2B_REPORT.md). |
| 2C | 2B | Internal engine, fixed graph fan-out and fan-in, learner projection, interrupt/resume, and durable checkpoints. Verification is recorded in the [Phase 2C report](PHASE_2C_REPORT.md). |
| 2D | 2C | Persist owned lessons, grading evidence and tentative observations. Verify concurrency, epoch invalidation and recovery. See the [Phase 2D report](PHASE_2D_REPORT.md). |
| 2E | 2D | Rank reviewed evidence, target one fresh retest, and reconcile resolution, late evidence and epochs. Verify two-lesson scenarios on both databases. See the [Phase 2E report](PHASE_2E_REPORT.md). |
| 2F | 2E | Consolidate the classroom application, enforce the single-worker boundary, verify recovery and provide evaluation and demo tooling. See the [Phase 2F report](PHASE_2F_REPORT.md). |
| W1 | 2F and separate authorization | Implement verified Supabase sessions, jobs, ownership-scoped routes, projection allowlists and idempotency. Contract and DB race tests pass. |
| W2 | W1 | Build topic selection, lesson, quiz, result, history and memory views. Browser and accessibility walkthrough passes. |
| P1 | W2 | Containerize API/web/worker, verify migration order and backups, deploy staging and measure failure rates, latency and provider usage. |
| P2 | P1 | Review educational accuracy, privacy and security controls. Exercise incident and restore procedures. Gate student-facing rollout. |

See [Roadmap](ROADMAP.md) for phase exits. The latest authorization covers development of every remaining Phase 3 milestone, 3G through 3M. Keep live Gemini, independent educational review and outstanding review gates open. Do not mark a product task complete based on synthetic fixtures alone when the task calls for a real provider or authenticated integration.


## Phase 3A authentication

3A covers verified identity, idempotent learner provisioning, session management and synthetic account flows. 3B implements durable job execution. See the [Phase 3B report](PHASE_3B_REPORT.md). The [roadmap](ROADMAP.md) defines subsequent Phase 3 boundaries.

Phase 3C adds authenticated REST, gate security and generated frontend contracts. Phase 3D classroom screens use those contracts.


## Phase 3D classroom workspace

Phase 3D delivers protected topic selection and lesson reading. Phase 3E provides the assessment interaction. The approved development scope extends through Phase 3M.

Phase 3E ships quiz submission and results through the existing API. See the [verification report](PHASE_3E_REPORT.md).

See the [Phase 3 execution tracker](PHASE_3_EXECUTION_STATUS.md) for sequencing, verification and open gates.

Phase 3J prioritizes whiteboard annotations and browser animation. Phase 3K prioritizes voice tutoring before podcasts. Phase 3M verifies active capabilities. The owner moved educational video generation to [future feature expansion](FUTURE_FEATURE_EXPANSION.md).

## Approved Phase 4 sequence

Follow [the execution record](PHASE_4_EXECUTION_STATUS.md) for 4A dependency security and recovery, 4B provider and device acceptance, 4C staging and restoration, 4D curriculum review, 4E security, privacy and accessibility, 4F capacity and costs, 4G pilot preparation and 4H release assessment. Each real cohort and release requires explicit authorization.
