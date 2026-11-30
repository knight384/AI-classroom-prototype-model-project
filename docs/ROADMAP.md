# Roadmap

Phase 0 is complete. Phase 1 implementation and local verification are recorded in the [phase report](PHASE_1_REPORT.md). Close the live Gemini gate, obtain review approval, and verify hosted CI before advancing. Phase 2 remains pending.

| Phase | Scope and entry point | Exit evidence |
| --- | --- | --- |
| 0 · Discovery and design | Analyze the PDF and verify documented APIs. Use [PDF analysis](PDF_ANALYSIS.md) and [stack evidence](TECH_STACK.md). | Reviewed reference mapping, target contracts and explicit verification gaps. |
| 1 · Foundation | Confirm repository root, bootstrap web/API and CI, create version locks, typed config and health endpoints. Spike real database migration/checkpoint start, restart and resume. Run an isolated Gemini adapter smoke with synthetic content. | Clean locked installs, web build, health checks, migration checks on both DBs, resumable checkpoint smoke and recorded provider results. |
| 2 · Classroom engine | Build the role graph, provider validation, quiz gate, deterministic grading, memory writes and retest selection. Follow [Architecture](ARCHITECTURE.md) and [Database](DATABASE.md). | Two-lesson integration proves branch overlap, correct feedback, restart safety and relevant retest. Real adapter passes reviewed fixtures before product integration. |
| 3 · Authenticated web slice | Wire Supabase, jobs, durable submission, business projections, lesson history and memory controls. Build the [API](API_SPEC.md) and [UX](UI_UX.md). | Browser flow succeeds for new and returning learners. Cross-account, duplicate-tab, slow-provider and clear-memory cases pass. |
| 4 · Pilot and verification | Prepare Docker deployment, recovery and privacy procedures. Run the [testing](TESTING.md) and [security](SECURITY.md) gate. | Measured staging quality/cost, tested restores and deletion, incident ownership and approvals before student enrollment. |

Phases are sequential and each has a reproducible test boundary. Use test doubles only in tests, keep checkpoint schema setup out of competing startup replicas, and verify actual SDK shapes before adopting examples. Future increments require separate requirements. Candidate increments include mastery and spaced repetition, textbook RAG and a Research Agent, adaptive difficulty and an Evaluator or Revision Agent, then Director-driven classroom interaction, voice and whiteboard.
