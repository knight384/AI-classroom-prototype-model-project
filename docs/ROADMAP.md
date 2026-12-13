# Roadmap

Phase 0 is complete. Phase 1 is implemented and published as draft PR #1, with successful push and PR workflow runs. The owner approved Phase 2A development while live Gemini, independent review and final Phase 1 CI acceptance are deferred. See the [Phase 1 report](PHASE_1_REPORT.md) and [Phase 2A report](PHASE_2A_REPORT.md).

| Phase | Scope and entry point | Exit evidence |
| --- | --- | --- |
| 0 · Discovery and design | Analyze the PDF and verify documented APIs. Use [PDF analysis](PDF_ANALYSIS.md) and [stack evidence](TECH_STACK.md). | Reviewed reference mapping, target contracts and explicit verification gaps. |
| 1 · Foundation | Confirm repository root, bootstrap web/API and CI, create version locks, typed config and health endpoints. Spike real database migration/checkpoint start, restart and resume. Run an isolated Gemini adapter smoke with synthetic content. | Clean locked installs, web build, health checks, migration checks on both DBs, resumable checkpoint smoke and recorded provider results. |
| 2 · Classroom engine | Build the role graph, provider validation, quiz gate, deterministic grading, memory writes and retest selection. Follow [Architecture](ARCHITECTURE.md) and [Database](DATABASE.md). | Two-lesson integration proves branch overlap, correct feedback, restart safety and relevant retest. Real adapter passes reviewed fixtures before product integration. |
| 3 · Authenticated web slice | Wire Supabase, jobs, durable submission, business projections, lesson history and memory controls. Build the [API](API_SPEC.md) and [UX](UI_UX.md). | Browser flow succeeds for new and returning learners. Cross-account, duplicate-tab, slow-provider and clear-memory cases pass. |
| 4 · Pilot and verification | Prepare Docker deployment, recovery and privacy procedures. Run the [testing](TESTING.md) and [security](SECURITY.md) gate. | Measured staging quality/cost, tested restores and deletion, incident ownership and approvals before student enrollment. |

### Phase 2 milestones

| Milestone | Scope |
| --- | --- |
| 2A | Production LLM provider abstraction, Gemini integration and simulated SDK verification |
| 2B | Typed classroom domain, four independent agents, versioned prompts, quiz validation and deterministic assessment |
| 2C | Internal classroom engine, fixed parallel graph, learner-safe interruption and durable restart recovery. See the [Phase 2C report](PHASE_2C_REPORT.md). |
| 2D | Transactional business storage, immutable assessment evidence, epoch-scoped student memory and checkpoint reconciliation. See the [Phase 2D report](PHASE_2D_REPORT.md). |
| 2E | Reviewed synthetic catalog, deterministic memory retrieval, fresh targeted retests and evidence-ordered resolution. See the [Phase 2E report](PHASE_2E_REPORT.md). |
| 2F | Integrated classroom service, reconciliation, evaluation harness and synthetic demo. See the [Phase 2F report](PHASE_2F_REPORT.md). |

The owner extended the exception to Phase 2B. Live Gemini, outstanding review and final Phase 1 acceptance remain open. The owner also authorized Phase 2C under the exception. The owner authorized Phase 2D under the same exception. The owner authorized Phase 2E under the existing exception. The owner authorized Phase 2F under the existing exception. Formal Phase 2 acceptance still requires live Gemini evidence, independent educational review and outstanding review. Each subsequent milestone requires authorization.

Phases are sequential and each has a reproducible test boundary. Use test doubles only in tests, keep checkpoint schema setup out of competing startup replicas, and verify actual SDK shapes before adopting examples. Future increments require separate requirements. Candidate increments include mastery and spaced repetition, textbook RAG and a Research Agent, adaptive difficulty and an Evaluator or Revision Agent, then Director-driven classroom interaction, voice and whiteboard.

## Phase 3 milestones

| Milestone | Scope |
| --- | --- |
| 3A | Authentication, verified identity and account management |
| 3B | Durable commands, queue leases, business fencing and recovery. See the [Phase 3B report](PHASE_3B_REPORT.md). |
| 3C | Ownership-scoped classroom API, idempotency and response contracts |
| 3D | Topic selection and classroom lesson experience |
| 3E | Quiz submission, processing and assessment results |
| 3F | Lesson history, evidence-based analytics and memory controls |
| 3G | Authenticated browser regression, accessibility and reliability |
| 3H | Staging and privacy readiness review before pilot authorization |
| 3I | Document intelligence, conversational tutoring and study notes |
| 3J | Structured visual learning and interactive whiteboards |
| 3K | Voice tutoring and original AI characters, followed by educational podcasts |
| 3L | Flashcards, spaced repetition, study planners and mock exams |
| 3M | Advanced integration, security, performance and final verification |

Phase 3A was explicitly authorized while formal Phase 2 acceptance remains open. Phase 3B was explicitly authorized. Phase 3C was explicitly authorized. Phase 3D was explicitly authorized. Phase 3E was explicitly authorized. The latest authorization covers implementation of all remaining milestones, 3G through 3M. Phase 4, public deployment, enrollment and paid external work remain outside this scope.

Phase 3C implements the [classroom contracts](CLASSROOM_API_GUIDE.md). Live Gemini and Supabase, independent review and enrollment gates remain open.


## Phase 3D classroom workspace

Phase 3D implements the classroom design system and workspace foundation. The [learning platform vision](LEARNING_PLATFORM_VISION.md) records separate proposals.

Phase 3E ships quiz submission and results through the existing API. See the [verification report](PHASE_3E_REPORT.md).

See the [Phase 3 execution tracker](PHASE_3_EXECUTION_STATUS.md) for sequencing, verification and open gates.

The owner deferred educational video generation and video-specific verification to [future feature expansion](FUTURE_FEATURE_EXPANSION.md).

Phase 3 verification on the PR #24 baseline uses the [current release gates](DEPLOYMENT_READINESS.md).

## Approved Phase 4 sequence

Follow [the execution record](PHASE_4_EXECUTION_STATUS.md) for 4A dependency security and recovery, 4B provider and device acceptance, 4C staging and restoration, 4D curriculum review, 4E security, privacy and accessibility, 4F capacity and costs, 4G pilot preparation and 4H release assessment. Each real cohort and release requires explicit authorization.
