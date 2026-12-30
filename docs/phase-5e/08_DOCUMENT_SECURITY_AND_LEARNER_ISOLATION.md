# Authorization and withdrawal evidence

The gateway still sends same-origin authenticated requests and disables response caching. Document query values are hints. The server verifies ownership on every read and command. The client renders extracted strings as text. No credentials, drafts or excerpts enter query strings. Existing durable jobs retain lease fencing. Keep one graph worker per database.

[Signed backend coverage](../../apps/api/tests/test_study_documents.py) includes another owner's 404s, cancellation before page publication, denied replay and deletion during pending tutor and note work. [Tutor job tests](../../apps/api/tests/test_tutor_jobs.py) and [visual job tests](../../apps/api/tests/test_visual_jobs.py) exercise invalidation and recovery. The local 357-test run passed on SQLite and disposable PostgreSQL.

A signed browser scenario loads page two, signs out and revisits the URL under a second synthetic account. The document is unavailable and the page endpoint returns 404. Dialog removal is checked separately. These checks do not establish instant revocation of already displayed content in another device or absence of every heap reference. Live identity and privacy approval remain open.
