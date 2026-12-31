# Security and integrity

Only synthetic accounts and fixtures. The server derives identity from the signed session. No owner IDs supplied by presentation controls. Same-origin gateway checks, lease fencing, withdrawal, assessment receipts and deterministic grading stay in place. Keep one graph worker per database.

Review test_decks.py, test_classroom_api.py, test_flashcard_generation.py and test_mock_exams.py for ownership, replay, revision and stale-source controls. The mock test races submissions, checks the stored answer after late submission, verifies unanswered counts and checks replay. Browser checks inspect the unreleased response and DOM. No new keys or provider context are exposed. These checks cannot prove absence of every leak. Zero retained revoked previews remains a 5E handback requirement.
