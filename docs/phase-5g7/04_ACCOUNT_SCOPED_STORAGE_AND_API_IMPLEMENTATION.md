# Account storage and gateway

[0024](../../apps/api/migrations/versions/0024_presentation_preferences.py) follows 0023_mock_exam_attempts. Upgrade before enabling the client. The learner foreign key doubles as the primary key and cascades on deletion. JSON settings, opaque revision and latest command digest require no educational backfill. The native rehearsal explicitly checks 0024 during both current and previous application reads. Historical Docker rehearsals still pin their own 0023 archives. The expected schema is an internal test argument, never read from a request or recovery payload.

Run Alembic upgrade head against an isolated copy. Confirm a learner without a row reads defaults. Save and verify after reopening. Roll back application consumers before downgrading to 0023. Downgrade drops preference data, so preserve an authorized backup first. SQLite and PostgreSQL tests downgrade, inspect the learner and preference table boundaries, and upgrade again. This does not refresh encrypted recovery or deployment evidence.

GET and POST /api/classroom/me/preferences map to /v1/me/preferences. Supply X-Preference-Scope on both, Idempotency-Key on POST. Use no-store. Wrong scope is forbidden even with valid credentials.
