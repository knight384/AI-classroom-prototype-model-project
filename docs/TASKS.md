# Implementation backlog

| ID | Depends on | Deliverable and check |
| --- | --- | --- |
| F1 | Design review | Confirm isolated project Git root, scaffold web/API, setup uv/npm pins, CI, formatting, lint and type checks. Clean checkout resolves and builds with lockfiles. |
| F2 | F1 | Typed settings, minimal liveness/readiness, local DB paths, migrations and saver lifecycle. Reopen a paused synthetic graph on SQLite and Postgres and resume with the same thread. |
| F3 | F1 | Google adapter capability spike. Verify model discovery, text and structured response with synthetic prompts, error classification and usage. Record credential-dependent gaps. |
| E1 | F2, F3 | Versioned lesson DTOs, concept catalog, deterministic grading and role output validation. Invalid payloads fail explicitly. |
| E2 | E1 | Fixed graph with concurrent Quiz Master and Classmate, barrier, doubt replies, interrupt and restart recovery. Verify node timing and execution counters. |
| E3 | E2 | Track exact evidence by question ID and select relevant memory. Prove independent learners, no stale recalls after correct retest or memory clear. |
| W1 | E3 | Implement verified Supabase sessions, jobs, ownership-scoped routes, projection allowlists and idempotency. Contract and DB race tests pass. |
| W2 | W1 | Build topic selection, lesson, quiz, result, history and memory views. Browser and accessibility walkthrough passes. |
| P1 | W2 | Containerize API/web/worker, verify migration order and backups, deploy staging and measure failure rates, latency and provider usage. |
| P2 | P1 | Review educational accuracy, privacy and security controls. Exercise incident and restore procedures. Gate student-facing rollout. |

See [Roadmap](ROADMAP.md) for phase exits. Start with F1, then F2 and F3 independently. Finish the live F3 gate before moving into the engine phase. Do not mark a product task complete based on synthetic fixtures alone when the task calls for a real provider or authenticated integration.
