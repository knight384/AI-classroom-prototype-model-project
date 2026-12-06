# Private study document intake

The first Phase 3I checkpoint supports authenticated UTF-8 plain text and text-bearing PDFs through the FastAPI study endpoints. Use an active synthetic learner and an isolated database for testing. Apply Alembic revision 0006_private_study_documents before calling these endpoints.

| Method | Path | Contract |
| --- | --- | --- |
| POST | /v1/study/documents | Raw text/plain or application/pdf bytes and an X-Document-Name header with the matching extension. Returns metadata on successful extraction. Replaying identical bytes for the same owner returns the existing ID. |
| GET | /v1/study/documents | Returns up to 20 metadata records for the verified owner. |
| GET | /v1/study/documents/{document}/pages/{number} | Returns UTF-8 text for a one-based page number. Plain-text documents use page 1. |
| DELETE | /v1/study/documents/{document} | Removes the original and its extracted pages in one database transaction. |

Names are display metadata. The server generates IDs and stores original bytes and text in a private database row. No filesystem path comes from an upload, and no route serves the original PDF. Use encrypted, access-controlled database storage and an approved backup policy before staging real material. Document deletion concerns live data. Existing backup retention remains subject to approval.

Uploads are bounded to 2 MiB, 32 PDF pages and 60,000 extracted characters. The service accepts up to 20 documents per learner and two active intake requests per API process. PDF extraction runs in a separate process with limited decompression, a 15-second deadline and an address-space limit on supported Unix hosts. The Windows process has input, stream, output and time bounds. Encrypted, malformed and image-only PDFs are refused. The API commits only after successful extraction, so an interrupted or failed attempt leaves no partially visible document and can be retried. Processing currently happens during the request. Deployments need independent capacity and latency review before exposing this path to students. [pypdf security configuration](https://pypdf.readthedocs.io/en/7.2.0/user/security.html)

The authenticated Study materials workspace uses an explicit allowlist in the same-origin gateway. The browser presents request progress while the server extracts text and shows Ready after success. Failed extraction stays an actionable error and does not create a visible document. The gateway forwards approved media types and a verified bearer only to the configured backend, enforces the upload bound and Origin checks, and forwards bodyless deletion responses without caching. Extracted text displays as plain text.
## Retrieval baseline

The internal lexical retriever accepts up to five selected document IDs, a query of up to 500 characters and returns at most six 800-character passages. It queries the selected rows using the verified owner before reading page text. Source identifiers derive from the document, extraction version, one-based page and offset. Results are stable across repeated reads of the immutable document. Committed deletion makes the source unavailable to new queries. The tutor and any future pending generation still need source revalidation before publishing, so an in-flight retrieval should never be treated as a deletion-proof snapshot.

The tutor API uses this baseline. The authenticated Ask Anything workspace uses this baseline. Notes, durable processing jobs, retention controls and a replaceable storage adapter remain in Phase 3I.
## Tutor API checkpoint

The private tutor API is available under /v1/study/conversations. GET lists owned conversations, POST creates a titled conversation, and GET or DELETE with its ID reads or removes it. POST to /title renames it. POST to /turns accepts a question, up to five document IDs and an Idempotency-Key. A repeated key and identical payload returns the saved conversation. A reused key with a different payload conflicts.

The tutor sends the existing provider a bounded JSON payload of the question, recent learner questions and numbered excerpts. It sends no learner identifier. The system instruction treats excerpts as untrusted. The server rejects unknown citation numbers and maps accepted ones to the actual stable passage, page and offset. This validates provenance. Educational accuracy remains an independent review gate.

Generation runs outside the database transaction. Publication uses the owner write lock and rechecks the conversation snapshot and all requested document IDs. Source deletion under that same lock removes existing derived answers and citations. In-flight work cannot recreate a deleted conversation or publish a response based on a document that disappeared. Durable background generation and configurable retention remain future work within Phase 3I.
## Ask Anything workspace

Learners can open Ask Anything from the protected workspace, create or reopen a conversation, choose up to five study documents, ask a question, rename a conversation and confirm deletion. The gateway forwards only allowlisted operations to the trusted backend, validates Origins on mutations and sends the verified bearer server-side. An uncertain turn can be retried with the same key while the question and source selection stay the same. Answers and excerpts render as text.

A citation opens the study library at the document and page recorded by the API. The library resolves the identifier from the authenticated owner list before reading the page, and the page endpoint checks ownership again. After source deletion, reopening the conversation shows the withdrawn answer state and no links to that source.

## Private study notes

Notes can be generated from selected private documents, a completed lesson owned by the learner, or a reviewed topic. The provider returns structured sections for summaries, definitions, formulas, examples, common mistakes and revision questions. Document citations resolve to bounded page excerpts. Lesson and topic notes have no document citations.

The learner can rename a note, save their own text, delete a note and download a plain-text copy. Learner-written text is stored separately from generated sections. The server rechecks source availability before publication, reads and export. Source deletion withdraws generated content and citations in the same transaction while preserving the learner's title and text. Concurrent edits use revision checks. Retries reuse the original command result, and deleting a note removes its content while retaining a bounded command tombstone to reject late retries.

Generation uses a bounded synchronous request. Durable document processing and generation, additional safe formats and retention policy remain part of Phase 3I.

## Durable document processing

Uploads require a UUID Idempotency-Key and return HTTP 202 after the original bytes, owner-bound extraction job and upload receipt commit together. Repeat requests with identical bytes return the original document while it exists. A repeat key with different bytes conflicts. A repeat key for a deleted document returns 404. A separate command can intentionally upload a new copy. Each owner is limited to 20 current documents and 200 retained upload receipts until the retention policy is implemented.

The library polls for persisted Queued, Processing, Ready and Extraction failed states while a document is pending. Previews and retrieval require Ready. Transient extraction failures use the existing worker backoff within its attempt budget. Unsupported documents fail permanently. A failed document can be removed and a readable copy uploaded.

PDF parsing runs in a subprocess with the existing 15-second deadline, a bounded input and output, and no temporary source files. The worker releases the database transaction before extraction. Publication checks the owner, active lease generation and document ID, then commits extracted pages and job success together. Deletion removes the original, its pages and its processing job together and withdraws existing dependent notes and tutor content. Retained receipts prevent retries of an old upload from re-creating a deleted document. One graph worker per database remains required.

### Development without a model service

With the database migrated, run `uv run --locked python -m classroom.worker --documents-only` from the API working directory. This mode processes accepted uploads without opening a model provider or a graph checkpointer. It uses the same database admission lock as the normal worker. Stop it before starting the normal classroom worker, which also processes document jobs and requires the existing model configuration. Queued classroom jobs stay queued in document-only mode.

## Durable tutor turns

The Ask Anything workspace now records an owner-scoped tutor command and its queue job in one transaction. It follows persisted queued and running states, and reopening a conversation resumes monitoring its active turn. A replacement worker can resume a command after its lease expires. Publication saves the turn and marks the job succeeded in one transaction. The worker uses the existing provider deadline and citation validation, and tutor turns remain outside the assessment evidence pipeline.

Conversation or source deletion invalidates pending jobs and clears their payloads. A bounded receipt is retained to prevent a deleted request from being accepted again. Existing published source answers still follow source-withdrawal rules. One active turn per conversation is allowed.

## Durable study-note generation

The Notes workspace now submits owner-scoped commands to the existing leased worker. The receipt identifies the new note, and the note becomes readable only when the validated output and successful job state commit together. Replaying the command returns the same receipt. Reopening the workspace exposes pending work for checking or cancellation. Cancelling a pending job or deleting its source fences the worker and clears its stored request. Deleting a completed note also invalidates its receipt. Existing generated sections, learner edits, revision checks and export semantics remain in place.

## Office document support

Study Materials accepts text-based DOCX and PPTX along with plain text and PDF. Office packages use the existing private upload and worker pipeline. Word body text is one logical preview page. That reference does not represent print pagination. PowerPoint pages follow the internal presentation slide order.

The isolated extractor reads only the required XML members. It rejects encrypted entries, traversal paths, macros, XML DTDs and entities, external slide targets, oversized ZIP members, high compression ratios, and packages with more than 32 presentation slides. It does not unpack to disk, follow external relationships, run active content, or extract images. JPEG and PNG remain pending because there is no verified OCR or vision adapter in this workspace.

## Private originals, quotas and retention

Original file bytes live behind a transactional storage interface. Both local SQLite and PostgreSQL use the database adapter, which stores bytes in a separate private table. A composite foreign key ties the binary to its document and owner. Metadata, the original and the extraction command commit together. A deletion removes the blob and invalidates dependent generation jobs in the same transaction. The original never appears in a public download endpoint or filesystem path.

Use STUDY_OWNER_MAX_DOCUMENTS, STUDY_OWNER_MAX_BYTES and STUDY_OWNER_MAX_UPLOAD_RECEIPTS to lower each learner's document, aggregate original-byte and upload receipt allowances. STUDY_OWNER_MAX_GENERATION_RECEIPTS caps tutor and note receipts separately. Configuration cannot raise these limits above the existing hard caps.

STUDY_DOCUMENT_RETENTION_DAYS defaults to zero. When explicitly enabled, the admitted worker removes aged documents in batches of up to 20 during idle checks, including their original bytes, extracted text and pending jobs. The worker follows the same source withdrawal rules as manual deletion and retains minimal command receipts. Broader conversation, note, receipt and backup retention still requires its own policy and verification.

Conversation and note expiry are also opt-in. STUDY_CONVERSATION_RETENTION_DAYS and STUDY_NOTE_RETENTION_DAYS measure age since the last edit. STUDY_PENDING_GENERATION_RETENTION_HOURS measures age since acceptance and applies only to queued or running tutor and note jobs. Zero disables a policy. The worker rechecks age and status after taking the owner lock. It retains the bounded, redacted idempotency receipts so old requests cannot recreate deleted data. No removal from backups or external provider systems is implied.
