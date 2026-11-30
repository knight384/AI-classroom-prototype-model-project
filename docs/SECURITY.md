# Security and privacy

## Trust boundaries

Next.js forwards a Supabase access token to FastAPI over an authenticated network path. Validate Supabase JWTs against a configured asymmetric issuer and fixed JWKS endpoint. Allow only configured algorithms, require expiry and a UUID subject, validate audience and handle key rotation. The MVP requires asymmetric signing. Ownership checks are mandatory for all reads and writes. Use least-privileged migration and runtime DB roles, private checkpoint access, and owner-scoped repository queries. See [Supabase JWT verification](https://supabase.com/docs/guides/auth/jwts).

Protect cookie-backed mutations in the BFF with Origin validation and same-site cookies. Use secure session handling, no-store responses, and token refresh through Supabase SSR. Keep provider/DB credentials server-side, outside client bundles, source and images. Scope provider keys by environment and rotate on exposure. Use TLS and secrets injection.

Treat generated text, model prompts, catalog inputs and learner data as untrusted at the application boundary. Use stable allowlisted topic IDs, schemas and size limits, parameterized queries, safe text rendering and restrictive CSP. Keep tools disabled for MVP role prompts. Filter prompt inputs to a minimum. Keep quiz keys and raw checkpoints private. Rate-limit commands per learner, enforce a global budget and concurrency limits, and use auditable request IDs with content-free logging.

## Student data and launch gates

Store only the data required for the learning loop. Minimize provider payloads and omit identity and credentials. Verify provider terms, data handling, region and applicable school/parent consent requirements before any minor's data enters the system. Use a provider configuration approved for student data. Retention and account deletion responsibilities, backup windows, and operator access need explicit approval. Memory clear is separate from account erasure, and the UI explains retained lesson history.

Block pilot enrollment until student eligibility, consent, processor terms, retention and deletion verification are approved. Capture deletion and incident events without personal content. Reapply deletion records when restoring backups. Test cross-account isolation, secret scanning, auth rotation, prompt injection and irrecoverable deletion windows in staging. Assign incident response and dependency patch ownership before launch.
