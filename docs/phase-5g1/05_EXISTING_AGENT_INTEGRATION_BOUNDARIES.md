# Existing agents and authority

| Existing role | Default guide | Responsibility |
|---|---|---|
| Teacher | Nera Vale | Explain reviewed material |
| Quiz Master | Sera Holt | Produce validated assessment questions |
| Classmate | Tavi Reed | Clarify and explore alternatives |
| Tracker | Ivo Dune | Interpret released progress and evidence |

All seven can present each role. A Sera-led explanation still displays Teacher. Server authentication, source filtering, learner memory and epoch checks, deterministic grading, accepted receipts and scheduling stay outside profiles. During assessment request neutral role text only.

No changes to [agents](../../apps/api/classroom/agents/), [LangGraph](../../apps/api/classroom/workflow/graph.py), [grading](../../apps/api/classroom/domain/assessment.py) or [tutor](../../apps/api/classroom/tutor.py). Keep one graph worker per database. Never add character choice to thread IDs, assessment answers or ownership keys.
