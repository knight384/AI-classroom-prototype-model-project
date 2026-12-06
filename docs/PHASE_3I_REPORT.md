# Phase 3I private document intake checkpoint

Phase 3I has started with a private backend intake slice. An active authenticated learner can ingest bounded plain text and PDF, list scoped metadata, read extracted text by page and delete the original and extracted text atomically. Outputs contain display metadata and extracted text. The storage row keeps uploaded bytes private and represents an intake only after extraction succeeds.

The API uses the existing learner verification and repo transaction locks. SHA-256 deduplication is scoped to one learner and enforced in the database. Every list, preview and delete filters by verified owner. The raw-body route applies its own deadline and 2 MiB limit after authentication. Existing classroom command limits are unchanged. The pypdf 7.2.0 parser runs in a separate bounded subprocess with external JBIG2 disabled. No synthetic runtime responses or paid services were added. [Parser configuration](https://pypdf.readthedocs.io/en/7.2.0/user/security.html)

The first PDF test exposed that pypdf 7 removed legacy module-level limit setters. The implementation uses the pinned release's configuration API and the intake subsequently passed on SQLite and PostgreSQL. The first migration test run still expected revision 0005. The migration assertions were updated for the new head. The final run passed all eight intake, migration and existing signed classroom API cases on SQLite and real PostgreSQL in 84.58 seconds. Ruff lint and formatting passed. OpenAPI and TypeScript contracts were regenerated.

## Next implementation task

Use the verified library and retrieval baseline to implement owner-scoped tutor conversations and generated answers. Persist references to actual returned passages and revalidate them at publish and read time. Then add editable study notes and supported exports. Use the Phase 3I acceptance criteria from the recovered self-contained brief. The current backend commits only ready rows. Durable processing status and recovery, configurable retention, further file formats and original-file storage adapters still need implementation and verification.

Docker runtime and all live-service, educational review, formal acceptance, accessibility, privacy, enrollment and distributed checkpoint fencing gates remain open.
## Verified library and retrieval

The browser library supports bounded upload through the authenticated same-origin gateway, duplicate acknowledgment, plain-text page preview and confirmed deletion. The integrated Chromium test passed through Next.js, FastAPI and migrated SQLite using synthetic identity. It verified rejection of signed-out reads, cross-origin and oversized uploads, inert markup, 390-pixel reflow, dark mode, keyboard cancellation, deletion and a subsequent 404 preview. The original integrated classroom scenario and all 23 browser regression cases also passed. ESLint, TypeScript and the Next.js production build passed.

- [Mobile study library](phase-3i-screenshots/study-mobile.png)
- [Desktop study library in dark mode](phase-3i-screenshots/study-desktop-dark.png)

Deterministic lexical retrieval now returns bounded passages with stable IDs, document names, page references, offsets and an extraction version. Owner filtering applies before extracting page contents into the service. Both SQLite and PostgreSQL intake tests passed after adding assertions for stable references, foreign-owner exclusion and post-delete retrieval. Pending task invalidation still needs a persistence design when asynchronous generation is introduced.
## Private tutor backend checkpoint

The API persists learner-owned conversations and bounded question-and-answer turns. Learners can list, reopen, rename and delete conversations. Matching source excerpts are numbered before provider invocation. The API resolves those numbers to stored passages and rejects invalid citations. Conversation data stays separate from the authoritative classroom assessment, grading and memory tables.

Repeated turn commands replay the persisted result. Source deletion immediately withdraws existing derived answers and citations in the database transaction. Publication after generation rechecks ownership and document presence under the same learner lock. No worker or durable generation job was added in this checkpoint. Live-provider performance and educational review remain open. Eight targeted intake, migration and signed API tests passed on SQLite and real PostgreSQL in 36.75 seconds. The tests used an injected provider to verify invalid citations, provider failure, duplicate requests, cross-owner isolation, source withdrawal and deletion during generation. Ruff lint and formatting passed, and OpenAPI and TypeScript contracts were regenerated.

The protected Ask Anything workspace connects the tutor backend to the same-origin gateway. It supports private history, renaming, document selection, bounded turns and confirmation before conversation deletion. Citation links open the authorized extracted page, and a reopened conversation shows withdrawn answers after source deletion.
## Ask Anything browser checkpoint

Ruff, ESLint, TypeScript and the Next.js production build passed. All 23 Chromium regression cases reported passing. Three full-stack Chromium scenarios passed for classroom, study library and tutor using the real gateway, FastAPI and migrated SQLite with an explicit synthetic provider. The tutor scenario verified anonymous and foreign-origin rejection, persistent history, a page citation, source withdrawal and conversation deletion. This verifies application behavior with a synthetic tutor and does not close the live Gemini or educational review gates.

- [Mobile tutor with a cited answer](phase-3i-screenshots/tutor-cited-answer-mobile.png)

Next implement private study notes. Start with structured generation and owner-scoped editable persistence, then apply deletion revalidation and safe export before moving beyond Phase 3I.

## Private AI study notes checkpoint

The Notes workspace supports generation from private documents, completed owned lessons and reviewed topics. Structured content includes summaries, definitions, formulas, examples, common mistakes and revision questions. Learners can edit the title and their own text, delete notes and export plain text. Generated sections stay read-only so their provenance remains distinct from learner edits.

Owner-scoped persistence validates citation references and checks sources again before publication. Source deletion withdraws generated note text and citations in the same transaction, preserving learner-authored text. Revision checks prevent stale edits. Note deletion discards content and preserves a bounded command tombstone to prevent retry-driven recreation.

ESLint, TypeScript, Ruff and the production Next.js build passed. Playwright reported all four integrated Chromium scenarios passing, including note generation with the explicit synthetic provider, editing, mobile reflow, export and source withdrawal.

- [Mobile study note](phase-3i-screenshots/study-note-mobile.png)
- [Desktop study note](phase-3i-screenshots/study-note-desktop.png)

The next implementation task is durable document processing with persisted states, leased claims, restart recovery and stale-job invalidation. Additional safe formats, retention acceptance and final Phase 3I regression remain open. Live Gemini verification and the other release gates remain open.

The targeted backend rerun passed all eight document, note, migration and signed classroom API cases in 79.58 seconds. It used SQLite and a real loopback PostgreSQL server. Contract generation, staged whitespace validation, restricted-file checks and credential-pattern scanning passed.

Static staging topology verification passed. In the 23-case Chromium regression run, the memory confirmation scenario timed out at the synthetic sign-in redirect while the form still showed "Please wait…". The failure occurred before memory actions and the host-side cause is unconfirmed. All other cases reported passing. Windows Playwright service teardown did not return a final process summary during this checkpoint, including after the four integration cases reported success.

The failing memory scenario passed on a focused single-worker rerun in 16.7 seconds. This confirms it can pass under the original assertion deadline. The cause of the earlier timeout remains unconfirmed.

## Durable processing schema checkpoint

Migration 0009 adds persisted queued, processing, ready and failed states. Existing documents default to ready. Page preview and source retrieval select only ready rows. Uploads still use synchronous extraction until atomic scheduling and worker dispatch are connected. Restart recovery and stale-job invalidation remain pending.

Ruff and contract generation passed. Targeted migration and study-document tests passed on SQLite and real local PostgreSQL with exit code 0 (4 passed in 24.00 seconds). This checkpoint did not rerun complete browser or backend suites.

## Durable document acceptance and extraction

Migration 0010 reuses the classroom queue for owner-bound extraction. Uploads return 202 after atomically persisting bytes, the extraction job and the upload receipt. The worker uses the existing finite retry and lease protocols. It publishes pages in the same transaction as job completion, eliminating a partial commit between those two changes. Deletion removes the processing job and invalidates prior uploads without removing independent learner writing.

The SQLite-only targeted run exited 0 with 2 passed and 2 PostgreSQL cases skipped in 97.91 seconds. The run with SQLite and real PostgreSQL reported 8 passed in 168.68 seconds for migrations, document intake and signed classroom API tests. Cases exercise a real PDF subprocess, resumed processing with an expired prior generation, independent database sessions, deletion before publication and a late upload replay. That simulates worker interruption at the business transaction boundary. A process-kill recovery matrix remains open. Initial concurrent runs timed out in the Windows extraction subprocess. The parser child was separated from the worker adapter, and the subsequent targeted runs passed at the preserved 15-second extraction deadline. The host-side cause is unconfirmed.

Ruff, generated OpenAPI and TypeScript contracts, ESLint and TypeScript validation passed. The first browser invocation started before the production build completed and reached no scenarios. See the next verification entry for any completed rerun. Full regressions and the pre-existing platform acceptance gates remain open.

### Processing UI and regression follow-up

The first integrated rerun exited 1 with three passes and one failure. The Study Materials card correctly hid Preview but used a hardcoded Ready label for the queued document. The card now announces its persisted state and shows page totals only when ready. The focused real-worker Chromium rerun exited 0 with one pass in 22.9 seconds. It captured the actual accepted upload before releasing the library poll, then verified the ready preview, inert text, deduplication and deletion. [Queued mobile study upload](phase-3i-screenshots/study-upload-queued.png)

The complete backend run exited 1 with 209 passes and two failures in 364.27 seconds. Both failures were schema drift caused by three deferred ORM columns declaring implicit nullability while their migrations require non-null data. Explicit non-null declarations now align the models with the existing schema without rewriting stored rows. Tutor and note source selection also filters for ready documents. A focused SQLite study regression after the source guard correction exited 0 with one pass and one PostgreSQL case skipped in 28.79 seconds.

The isolated schema check also found that Alembic depended on test import order to load the study models. Its environment now registers them explicitly. Both schema-drift checks passed against SQLite and real PostgreSQL, with six unrelated cases deselected, in 31.73 seconds and exit code 0. A full backend rerun after these corrections remains open.

The corrected integrated Chromium run exited 0 with 4 passed in 2.4 minutes. It used separately started Next.js and FastAPI processes with the test identity and provider. This produced a complete process summary and avoided the Windows Playwright-managed teardown problem. The underlying teardown and sign-in timeout causes remain unconfirmed. Ruff, ESLint, TypeScript, the production build, static staging topology and restricted-file checks passed. Full browser regression remains open.

The separate document worker process-exit test passed on SQLite and real PostgreSQL (2 passed, 17 deselected in 102.31 seconds, exit code 0). A child process claimed the job, ran actual PDF extraction and exited without publishing. An independent transaction expired its lease, and a replacement worker obtained generation 2, completed the job and published page 2 exactly once at the business-data boundary. The full interruption matrix remains open.

### Windows browser regression

The 23-case standalone Chromium suite returned exit code 1 with 20 passed and 3 failed in 7.9 minutes. The first assessment case exceeded its original five-second sign-in redirect deadline. The next two exceeded the existing 30-second test budget, including navigation to the second tab in the duplicate-submission case. The run did not reproduce the earlier processing-state assertion failure. The Windows performance and sign-in causes remain unconfirmed. No test deadlines were changed.

A credential-free document-only worker smoke test exited 0. It migrated a fresh SQLite database, accepted an owned plain-text upload, started the real CLI in an isolated directory with no provider credentials, and read the published text from page 1. The filtered recovery test also exited 0 with one SQLite pass, one PostgreSQL case skipped and 17 deselected in 77.95 seconds. It verified that a queued classroom job stayed queued while the document worker published.

The focused rerun of the three assessment cases exited 1 with all three hitting the unchanged 30-second test budget. In the mobile case, browser teardown disposed an intercepted response while it was reading the body, after the test budget expired. This run does not establish why the local workflow exceeded its budget. Keep the standalone browser gate open and use the isolated full-stack pass as separate evidence.

### Complete backend rerun

The complete pytest suite finished with 213 passed on SQLite and real local PostgreSQL in 1105.08 seconds (18 minutes 25 seconds), exit code 0. The command was `uv run --locked pytest -q --tb=short` with the disposable PostgreSQL database configured. This run began before the optional document-only CLI changes. Those changes have separate SQLite recovery and standalone CLI smoke evidence. The standalone Windows Chromium gate remains open. A check for local Linux via WSL returned Wsl/E_ACCESSDENIED, so no Linux results were obtained in this session.

## Durable tutor-turn checkpoint

The authenticated workspace now submits and polls durable turn jobs. Migration 0011 persists owner and conversation scoped commands. Publication and completion are atomic under the queue lease. Deletion invalidates both command payload and lease before the late result can publish. The pre-existing synchronous endpoint remains available for compatibility.

Ruff, ESLint, TypeScript, build and contract regeneration passed. Targeted migration, schema, study and tutor verification passed on SQLite and real PostgreSQL with exit code 0 (14 passed in 56.58 seconds). The expanded source- and conversation-deletion and expired-worker tests passed with exit code 0 (2 passed in 13.63 seconds). The traced integrated tutor browser scenario passed with exit code 0 (1 passed in 23.4 seconds). [Mobile durable tutor answer](phase-3i-screenshots/tutor-durable-answer-mobile.png)

## Durable note checkpoint

Migration 0012 persists bounded owner-scoped study-note commands. The browser submits a durable command and polls the worker's actual state. Cancellation, source deletion and note deletion release the queued work and suppress late publication. Retrying an already accepted command cannot overwrite learner-authored edits.

The final targeted database run passed all 16 cases on SQLite and real PostgreSQL in 66.52 seconds, with exit code 0. The first run had two fixture failures because the synthetic provider omitted required structured note fields. The corrected tests cover command replay, cancellation and note revisions. The first combined browser invocation recorded chunk 404s due to starting against a build directory being rewritten. Later tests in that run found artifacts left by earlier failures. See the isolated rerun for browser evidence.

### Browser verification and hosted comparison

Hosted Foundation [run 47542387592](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47542387592) passed on published commit 78582bd. It reported 213 backend cases in 56.62 seconds, all 23 Chromium cases in 40.0 seconds, and all four integrated cases in 24.1 seconds. The earlier post-merge run 47288927267 also passed.

The three previously timing-out assessment cases passed in an isolated traced Windows rerun (3 passed in 57.0 seconds, exit code 0). Each was executed with its original deadlines. The trace recorded successful sign-in actions with HTTP response times of 362 to 576 ms. Test durations were 16.9, 16.2 and 15.6 seconds. The fixtures create separate lessons and gate the first case's final result until the processing assertion. The earlier errors occurred across sign-in, whole-test budgets and second-tab navigation. These observations do not identify a single earlier cause or establish a recurrence of the PR #16 race.

After rebuilding and then starting the server separately, the four integrated Chromium scenarios passed with exit code 0 in 1.1 minutes. The observed note and tutor acceptance responses were 202 with queued receipts. The note scenario also verified source withdrawal, preserved learner edits, and plain-text export. [Mobile durable study note](phase-3i-screenshots/study-note-durable-mobile.png)

## Bounded Office ingestion

Migration 0013 allows the supported DOCX and PPTX media types. The existing extraction subprocess now handles Office ZIP packages within strict archive, member, expansion and output limits. It reads Word body paragraphs and PowerPoint slide text in the declared slide order. Macro packages, traversal, external slide targets, XML declarations that enable entities, malformed inputs and decompression bombs are rejected. Actual PDF and text behavior is unchanged.

The Office parser and signed upload tests passed on SQLite (6 passed, one PostgreSQL test skipped, exit code 0). The tests invoked the real subprocess for Word and PowerPoint, validated page ordering and checked rejection of unsafe archives. Ruff, ESLint, TypeScript, OpenAPI regeneration and the Next.js production build passed. JPEG and PNG have no verified OCR path and are excluded.

## Private storage and document retention checkpoint

Originals use a transaction-aware storage interface backed by SQLite and PostgreSQL. Migration 0014 separates original bytes from catalog metadata and binds them to the matching owner and document with a composite foreign key. The populated SQLite migration test verified that existing bytes survive the move. Document deletion removes the original and invalidates pending work in the same transaction.

The API supports configurable per-learner document counts, aggregate original bytes, upload receipts and generation receipts. Document age-based expiry is disabled by default. When enabled it uses the normal withdrawal and fencing path. Conversation and note retention schedules, pending-generation expiry and tombstone retention require additional implementation and policy verification.

The standalone Chromium rerun passed all 23 cases in 2.6 minutes with exit code 0. The four integrated cases passed in 1.1 minutes with exit code 0 on the current private storage and quota paths. Static staging and documentation link checks passed. The earlier backend run that overlapped the storage migration edit is invalid as final regression evidence. It exited 1 with 218 passes and four failures when older imports encountered the updated schema.

## Phase 3I verification boundary

The complete SQLite and real PostgreSQL regression run passed all 225 tests in 355.75 seconds with exit code 0. It included the original-bytes migration, data and job expiry checks at the document boundary, and recovery after a tutor process exited before publication. The follow-up retention run passed all 13 affected tests on both databases in 52.49 seconds with exit code 0. Conversation, note and pending-generation expiry default to disabled. The clean Windows Chromium rerun passed 23 cases and the latest integrated run passed four.

The Phase 3I implementation boundary is stable for existing formats and the local synthetic verification scope. JPEG and PNG recognition remain open without a verified OCR or vision provider. Bounded, redacted receipts remain required for replay prevention. Production retention and backup policies, live providers, Docker runtime, staging restore, distributed fencing, educational and accessibility reviews, privacy and enrollment all remain open.
