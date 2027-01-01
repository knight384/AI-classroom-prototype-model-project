# Operations inventory

Generated from apps/api/openapi.json and compared with create_app().openapi(). 59 path templates, 80 method pairs. 75 declare bearer security. All five health reads omit it. This is a defensive contract inventory, not a statement about public exposure.

Browser entry surfaces in W/app include root, auth/[mode] and auth/callback/[purpose]. Session actions handle sign-in, development registration, recovery and sign-out. Protect account and workspace data for dashboard, classroom and lesson ID, history, memory, study, tutor, notes, visuals, flashcards, exams and mock. Static Next resources and admitted portraits must contain no learner data. Treat default FastAPI schema and docs routes as internal (A/http/main.py:119). Verify explicit ingress policy for these and health. The Next gateway exposes only selected operations and validates method and path. Direct API clients require their own bearer validation. Do not infer a gateway mapping from a path alone.

Privileged operations are out of band. Restrict schema changes, checkpoint initialization, worker execution, retention, database restore, artifact promotion and secret rotation to separate roles. No admin browser interface identified. See [flows](03_SECURITY_ARCHITECTURE_AND_TRUST_BOUNDARIES.md).

| API template | Bearer required | Health only |
|---|---|---|
| `/api/v1/health` | — | GET |
| `/health` | — | GET |
| `/health/live` | — | GET |
| `/health/queue` | — | GET |
| `/health/ready` | — | GET |
| `/v1/lessons` | GET, POST | — |
| `/v1/lessons/{id}` | GET | — |
| `/v1/lessons/{id}/retry` | POST | — |
| `/v1/lessons/{id}/submission` | POST | — |
| `/v1/me` | GET | — |
| `/v1/me/memory` | DELETE, GET | — |
| `/v1/me/memory/operations/{id}` | GET | — |
| `/v1/me/preferences` | GET, POST | — |
| `/v1/study/conversations` | GET, POST | — |
| `/v1/study/conversations/{identifier}` | DELETE, GET | — |
| `/v1/study/conversations/{identifier}/title` | POST | — |
| `/v1/study/conversations/{identifier}/turn-jobs` | GET, POST | — |
| `/v1/study/conversations/{identifier}/turn-jobs/{job}` | GET | — |
| `/v1/study/conversations/{identifier}/turns` | POST | — |
| `/v1/study/decks` | GET, POST | — |
| `/v1/study/decks/revision` | GET | — |
| `/v1/study/decks/{identifier}` | DELETE | — |
| `/v1/study/decks/{identifier}/card-jobs` | GET, POST | — |
| `/v1/study/decks/{identifier}/card-jobs/{job}/drafts/{index}/accept` | POST | — |
| `/v1/study/decks/{identifier}/card-jobs/{job}/drafts/{index}/reject` | POST | — |
| `/v1/study/decks/{identifier}/cards` | GET, POST | — |
| `/v1/study/decks/{identifier}/cards/{card}/edit` | POST | — |
| `/v1/study/decks/{identifier}/cards/{card}/remove` | POST | — |
| `/v1/study/decks/{identifier}/cards/{card}/review` | POST | — |
| `/v1/study/decks/{identifier}/review-queue` | GET | — |
| `/v1/study/decks/{identifier}/title` | POST | — |
| `/v1/study/documents` | GET, POST | — |
| `/v1/study/documents/{document}` | DELETE | — |
| `/v1/study/documents/{document}/pages/{number}` | GET | — |
| `/v1/study/exam-goals` | GET, POST | — |
| `/v1/study/exam-goals/{identifier}/checklist` | GET, POST | — |
| `/v1/study/exam-goals/{identifier}/checklist/reschedule` | POST | — |
| `/v1/study/exam-goals/{identifier}/checklist/{task}/complete` | POST | — |
| `/v1/study/exam-goals/{identifier}/checklist/{task}/move` | POST | — |
| `/v1/study/exam-goals/{identifier}/edit` | POST | — |
| `/v1/study/exam-goals/{identifier}/plan` | GET | — |
| `/v1/study/exam-goals/{identifier}/remove` | POST | — |
| `/v1/study/mock-exams` | GET, POST | — |
| `/v1/study/mock-exams/timing` | GET | — |
| `/v1/study/mock-exams/{identifier}` | GET | — |
| `/v1/study/mock-exams/{identifier}/answers` | POST | — |
| `/v1/study/mock-exams/{identifier}/submit` | POST | — |
| `/v1/study/notes` | GET, POST | — |
| `/v1/study/notes/generation-jobs` | GET, POST | — |
| `/v1/study/notes/generation-jobs/{job}` | DELETE, GET | — |
| `/v1/study/notes/{identifier}` | DELETE, GET, POST | — |
| `/v1/study/notes/{identifier}/export` | GET | — |
| `/v1/study/saved-visuals` | GET, POST | — |
| `/v1/study/saved-visuals/{identifier}` | DELETE, GET | — |
| `/v1/study/saved-visuals/{identifier}/storyboard` | GET | — |
| `/v1/study/visual-jobs` | GET, POST | — |
| `/v1/study/visual-jobs/{identifier}` | GET | — |
| `/v1/study/visuals/{topic_id}` | GET | — |
| `/v1/topics` | GET | — |
