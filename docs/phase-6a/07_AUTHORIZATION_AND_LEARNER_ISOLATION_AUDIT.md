# Authorization and learner isolation

**R04, R08, R11.** In A/http/account.py, verified subject selects the provisioned active learner. A/http/classroom.py defines Owner through active_principal. Decorated resource handlers in the domain routers use Owner. This verifies the dependency boundary, not every possible object join. Roles below are required invariants to retain.

| Resource | Evidence under A/storage and T | Required negative checks |
|---|---|---|
| Account, presentation and guide | catalog.py, preferences.py, test_preferences.py | Switching subjects must clear old preferences and reject stale version updates |
| Document, original, preview | study.py, study_originals.py:29–47, test_study_documents.py | Owner and document must match, including withdrawn page and original |
| Conversation and citation | tutor.py, tutor_jobs.py, test_tutor_jobs.py | Other owner and deleted sources absent at retrieval, publication and subsequent read |
| Notes and diagrams | notes.py, note_jobs.py, visuals.py, test_note_jobs.py, test_saved_visuals.py | Prevent stale edits or publication after withdrawal |
| Classroom history and memory | api_reads.py, memory.py, commands.py, test_classroom_api.py | Check epoch and history semantics separately. Clear must not resurrect derived evidence |
| Decks, reviews and drafts | cards.py, decks.py, card_generation.py, card_reviews.py, test_flashcard_generation.py | Enforce parent deck and provenance, including learner acceptance |
| Goals, plans, checklists | exam_goals.py, planning.py, checklists.py, test_planning.py | Scope nested task and revision IDs to the same learner |
| Attempts and receipts | mock_exams.py, assessment.py, test_mock_exams.py | Reject another learner's resume, grade or receipt lookup |
| Background work | jobs.py:20, fencing.py:19–46, test_jobs.py | Reject changed owner, expired lease, wrong generation and replay with altered input |

The original table has an owner/document composite relationship. Application predicates remain mandatory. No RLS policy DDL found in apps/api/migrations. Actual PostgreSQL grants are unknown. Evaluate restricted roles and selective RLS with transaction-local identity, fail-closed missing context, no owner bypass, pool reset and explicit maintenance access. Prove SQLite parity at the repository layer. Never require a browser-controlled owner parameter.
