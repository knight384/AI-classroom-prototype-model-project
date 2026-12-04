# Security and privacy

## Trust boundaries

Next.js forwards a Supabase access token to FastAPI over an authenticated network path. Validate Supabase JWTs against a configured asymmetric issuer and fixed JWKS endpoint. Allow only configured algorithms, require expiry and a UUID subject, validate audience and handle key rotation. The MVP requires asymmetric signing. Ownership checks are mandatory for all reads and writes. Use least-privileged migration and runtime DB roles, private checkpoint access, and owner-scoped repository queries. See [Supabase JWT verification](https://supabase.com/docs/guides/auth/jwts).

Protect cookie-backed mutations in the BFF with Origin validation and same-site cookies. Use secure session handling, no-store responses, and token refresh through Supabase SSR. Keep provider/DB credentials server-side, outside client bundles, source and images. Scope provider keys by environment and rotate on exposure. Use TLS and secrets injection.

Treat generated text, model prompts, catalog inputs and learner data as untrusted at the application boundary. Use stable allowlisted topic IDs, schemas and size limits, parameterized queries, safe text rendering and restrictive CSP. Keep tools disabled for MVP role prompts. Filter prompt inputs to a minimum. Keep quiz keys and raw checkpoints private. Rate-limit commands per learner, enforce a global budget and concurrency limits, and use auditable request IDs with content-free logging.

## Student data and launch gates

Store only the data required for the learning loop. Minimize provider payloads and omit identity and credentials. Verify provider terms, data handling, region and applicable school/parent consent requirements before any minor's data enters the system. Use a provider configuration approved for student data. Retention and account deletion responsibilities, backup windows, and operator access need explicit approval. Memory clear is separate from account erasure, and the UI explains retained lesson history.

Block pilot enrollment until student eligibility, consent, processor terms, retention and deletion verification are approved. Capture deletion and incident events without personal content. Reapply deletion records when restoring backups. Test cross-account isolation, secret scanning, auth rotation, prompt injection and irrecoverable deletion windows in staging. Assign incident response and dependency patch ownership before launch.

## Phase 2B classroom boundaries

System instructions and JSON-encoded lesson data travel in separate provider fields. Keep learner identity out of agent inputs. Classmate receives only the topic and explanation. Validate generated shapes, sizes and entity IDs before composing results. Treat all generated strings as untrusted text at any future rendering boundary.

Expose only the learner quiz projection before submission. Keep internal answer keys and post-submission grading evidence private until authorization and submission checks exist. Tracker observations are tentative and carry the question and selected-option evidence, so downstream consumers can distinguish an inference from a verified belief.

## Phase 2C workflow boundaries

The workflow is an internal interface for trusted callers. Learner views and interrupt payloads project from the private checkpoint and exclude answer keys, prior notes, checkpoint identifiers and execution metadata. Results include designated answers only after completion. The checkpoint store itself contains quiz keys, learner context and submissions. Restrict its access and never serve raw checkpoints. Future API authorization and worker fencing remain required before exposing the workflow to users.

## Phase 2D business storage boundaries

The storage service takes an explicit owner UUID from a trusted internal caller. It never derives ownership from request bodies. Composite parent references constrain lesson, answer and observation ownership, while SQLAlchemy binds input values and hides SQL parameters in errors. The business layer exposes learner DTOs before acceptance and keeps answer keys and detailed evidence private.

Epoch invalidation blocks old contexts and future writes immediately at the business boundary. Checkpoint deletion is separate and reports pending cleanup. Assessment scores and private grading evidence have separate retention. Full erasure across archives, backups and multiple workers remains unverified. Authenticated ownership is still a Phase 3 requirement.

## Phase 2E adaptive boundaries

Recall validates owner, current epoch, topic membership and accepted incorrect evidence before using notes. The application supplies the retest target and does not send its observation ID or the original answer key to the model. Learner-facing adaptation flags exclude private observations and checkpoint addresses. Clear operations still invalidate stale graph context and report pending cleanup. Authentication and full erasure remain separate work.


## Phase 2F worker and data boundaries

The application takes explicit trusted UUIDs, returns learner-safe projections and logs operation, elapsed duration and normalized outcome. Existing provider metrics report request duration, retry count and available usage. Operational logs exclude generated lesson text, prompts, response payloads, submitted answers and keys. Untrusted model text remains data and the console demo renders it as plain text. Input schemas, scoped catalog selection and evidence validation reduce exposure. They do not establish educational truth or prevent every prompt injection.

Before real student enrollment, independently review identity verification, worker authorization, rate limits, renderer escaping, retention, account erasure across business records and checkpoints, data access, and deployment isolation. Memory clearing is scoped to educational observations and affected checkpoint context. It does not fulfill account erasure. The single-worker guard is an interim execution boundary; jobs with distributed fencing remain a Phase 3 requirement.


## Phase 3A authentication

Phase 3A trusts only HTTPS Supabase project JWKS, pins issuer, audience and asymmetric algorithms, limits refresh frequency and blocks expired caches during upstream failure. Verify token and account at the API before using the learner identity. Registration is closed by default. See [session and identity boundaries](SUPABASE_AUTH_SETUP.md).


## Phase 3B durable jobs

Queue commands bind ownership to a verified principal, and workers revalidate active account and epoch for graph work. Cleanup is authorized by the existing durable epoch change and only deletes marked checkpoint contexts. Lease expiry does not authorize parallel graph writers. Raw tokens, answers and prompt data do not enter the job queue or its logs.


## Phase 3C classroom API

Phase 3C verifies the bearer and active account, binds gates and encrypted cursors to the authenticated owner, and keeps answer keys out of pre-completion projections. The same-origin gateway validates write Origin and limits bodies and upstream responses. The persisted command budget is per learner. Infrastructure abuse controls and enrollment approvals remain separate.


## Phase 3D classroom workspace

The classroom renderer uses explicit React text nodes and keeps answer-key metadata out of the practice preview. The workspace verifies identity and continues to use the existing same-origin gateway.

## Phase 3E assessment experience

Drafts, gate tokens and unresolved submission intents are kept in component memory. The workspace remounts when its verified learner scope changes. On ambiguous outcomes the browser checks the owned lesson before replaying the same key and payload. Correct answers render only from a completed projection. The sign-in continuation accepts only a protected classroom lesson route with a UUID. The gateway checks learner ownership when the lesson reloads.

## Phase 3F history and memory

Memory clearing uses the authenticated same-origin gateway, a stable clear key and owner-scoped cleanup status. The browser hides previous observations after confirmation.
