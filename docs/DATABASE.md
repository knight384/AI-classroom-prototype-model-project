# Database design

Use SQLite for local development, with foreign keys enabled and one graph worker. Use PostgreSQL for production and CI parity. Apply Alembic migrations for business tables and a dedicated, serialized saver setup for LangGraph schema. Use UTC timestamps, UUIDs, explicit foreign keys, transactional state changes and portable domain constraints. Keep checkpoint tables behind dedicated database permissions where supported.

| Table | Important fields and constraints |
| --- | --- |
| learners | Supabase subject UUID PK, memory epoch, account status. |
| topics / concepts / topic_concepts | Stable reviewed IDs, prerequisites or related concepts curated via explicit topic mapping, catalog version. |
| lessons | ID, owner FK, topic FK, status, unique internal thread ID, graph version, memory epoch captured at recall, timestamps, diagnostic reason codes. Index owner and creation time. |
| quizzes / questions | One immutable quiz per lesson, three positions, stable question IDs, normalized concept, prompt, four choice texts, private key, optional targeted observation ID. Unique quiz and position. |
| submissions / answers | Unique submission per lesson, accepted time, question ID and choice A–D, composite uniqueness for submission/question. Record correctness and score for later audit. |
| memory_observations | Owner, concept, evidence question/submission, tentative note, status, epoch, timestamps, model/prompt versions. Unique evidence pair, composite ownership constraints as appropriate. Index owner, epoch, status, concept and recency. |
| jobs | Lesson, type, status, lease owner, lease expiry, generation/fencing counter, attempts, scheduled time. Index claimable status/time. Unique logical job key per operation. |
| idempotency_records | Owner, operation, resource scope, token, body digest, response reference, expiration. Unique owner/scope/token. |

Publish immutable quiz, random gate ID and expiry and awaiting-answers status together. Persist submission, answer rows, idempotency record and resume job together. Commit score, evidence and completion together. Use ownership-preserving foreign keys or verified parent joins so related rows cannot cross learners.

## Recall and clearing

Select unresolved notes in the current epoch for the same topic or catalog-linked concepts. Prefer exact concept mappings, then recency and stable IDs. Return at most three and pick one target. Avoid free-form model tags for joins. A correct targeted retest resolves the linked current observation and suppresses earlier unresolved observations for that concept through the retest time. Wrong attempts can create new evidence. Check epoch and evidence ordering in the same transaction as the write. Keep result correction prose separate from the reusable memory projection. Clearing advances the epoch and removes recall observations, including links and copies in persisted prompt context. Invalidate and delete checkpoints and unpublished outputs for active lessons that could reintroduce cleared context. Keep completed scores and quiz history under their own retention policy, redact copies of recalled notes, and tell learners when displayed lesson text may retain prior remediation. Account erasure covers lesson content, checkpoints, job payloads and backups according to approved policy.

No embeddings are required for the MVP. A later pgvector migration must specify data provenance, embedding model/version/dimension, ownership filtering before results enter prompts, index strategy measured on representative data, and deletion/re-embedding behavior.

## Phase 2C checkpoint implementation

The workflow uses the LangGraph async SQLite or PostgreSQL saver and JSON-serializable model projections. Use a separate local checkpoint file for one worker. Run the explicit PostgreSQL checkpoint setup once from a serialized deployment job before opening worker checkpointers. Schema setup stays distinct from the business Alembic revision. Checkpoint state carries a schema version and private thread mapping. It contains accepted answers and computed results, and has no cross-database transaction with the future submission outbox, durable job queue or memory repository.

## Phase 2D business schema

Alembic revision `0002_student_memory` follows `0001_foundation` and creates 12 domain tables. It is applied separately from LangGraph saver setup. The runtime database factory enables SQLite foreign keys on every connection and normalizes read timestamps to UTC. The [Phase 2D report](PHASE_2D_REPORT.md) lists the implemented tables and relationships. The design table above also includes future jobs and idempotency records.

A lesson's immutable quiz has private keys and scope-checked concept mappings. Answer and observation foreign keys include ownership and evidence. Unique accepted submissions and assessment rows bind one result to each lesson. The first transaction can retain scoring even if feedback never commits. Owner locks and expected epochs prevent old memory evidence from being inserted after a clear.

The internal epoch-clear operation deletes recall observations, redacts detailed feedback and the saved learner view, invalidates active lessons, and records checkpoints for deletion. Failed checkpoint deletions stay pending for retry. The score and private question/answer evidence follow separate retention. No public full-erasure operation is exposed.

## Phase 2E ranked recall and retest reduction

The synthetic catalog declares focus concepts and explicit one-hop links. Prerequisites are directed and related links are symmetric. Every eligible concept is a reviewed topic mapping. Recall requires an unresolved observation for the owner and current epoch, joined to a finalized assessment and an incorrect accepted choice. Sort by exact focus first, then linked concept, then descending observation creation time and UUID. Select up to three and target only the first.

A correct accepted retest resolves its still-open target and suppresses older unresolved observations for that owner, epoch and concept through its acceptance timestamp. Suppression uses the originating submission time even if feedback commits later. A later-finishing older wrong answer is stored as resolved when a successful adaptive retest already covers it. Incorrect retests and unrelated answers leave previous observations open. Newer accepted evidence stays eligible. Target binding, resolution and later observation status reuse `retest_targets` and `memory_observations`. Correct retest outcomes are evidence about one attempt and imply no concept mastery.


## Phase 2F reconciliation

Business records are authoritative for ownership, published representations, accepted answers, deterministic score and completed results. A published or accepted assessment resumes only when its checkpoint quiz exactly matches the immutable business quiz, including its keys. A missing or mismatched checkpoint preserves any committed grade and requires explicit reconciliation. Checkpoint deletion remains retryable after memory clearing commits. SQLite uses a process admission lock beside the business file. PostgreSQL uses one advisory lock per business database on a dedicated connection. See the [engine guide](CLASSROOM_ENGINE_GUIDE.md).


## Phase 3A authentication

Migration 0003_learner_status adds an account state to the existing learner table without replacing it. Existing records default to active. The verified Supabase subject is the learner primary key. Idempotent concurrent provisioning uses the existing uniqueness constraint, preserves memory epoch and history, and never reactivates an inactive row.


## Phase 3B durable jobs

Revision 0004_background_jobs creates jobs and idempotency_records. Jobs include logical operation, owner, optional lesson with composite epoch ownership, type, state, schedule, attempt limits, lease owner and expiry, generation, safe category and timestamps. Indexes support claim order, expiry and per-owner active counts. Receipts are unique by owner, operation, resource scope and hashed token. Request digest, receipt-to-job ownership and retention metadata remain durable. The receipt retention policy has no automatic expiration.


## Phase 3C classroom API

Revision 0005_classroom_transport adds persisted gate IDs and expiration to quizzes, indexes for owner command accounting and memory paging, and permits retry receipts. Existing lessons and receipts remain intact. Legacy published quizzes receive a gate when first served. Retry reuses the existing job ID, lesson and accepted submission.

Phase 3 verification on the PR #24 baseline uses the [current migration history](../apps/api/migrations/versions).
