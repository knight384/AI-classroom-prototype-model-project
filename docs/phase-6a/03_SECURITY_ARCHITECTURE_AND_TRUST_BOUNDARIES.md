# Security architecture and trust boundaries

| Flow | Transfer and control | Required verification |
|---|---|---|
| Browser → Next | Treat UI state, IDs, file bytes and return paths as untrusted. Use same-origin writes, private responses and constrained redirects (W/lib/auth-policy.ts, W/app/auth) | Reject foreign origins and unsafe returns, inspect browser caches after logout |
| Next ↔ Supabase | Server cookie adapter and code exchange, proxy refresh, HTTPS project origin (W/lib/supabase.ts, W/proxy.ts) | Review redirect allowlist and tenant controls separately |
| Next → API | Bounded body, allowlisted routes and backend, no redirects. API independently checks JWT, active principal and request schema (A/http/account.py) | Verify direct parity and internal routing. Restrict backend reachability |
| API → SQL | Bound owner queries and transactions for commands, receipts, originals, epochs and exam snapshots (A/storage) | Separate application, migration and recovery privileges. Protect SQLite files and PostgreSQL transport |
| DB → worker → checkpoint store | Lease, generation and expiry checks fence business publication (A/storage/fencing.py). Interrupts persist separately | One graph worker per database. Business fencing does not establish distributed checkpoint safety |
| Worker → parser | Byte stream to constrained child, text only returned (A/document_processing.py) | Enforce platform resource and egress isolation |
| Worker → Gemini | Minimal authorized context, untrusted structured response (A/providers/gemini.py, A/tutor.py) | Revalidate provenance and authorization before publication. Approve provider processing terms |
| SQL → learner | API projections and private gateway. No answer authority for client, model or persona | Test cross-owner reads, withdrawal and assessment redaction |
| CI → staging → recovery | Locked artifacts, operator-injected credentials and separate restore boundary (infra/staging, infra/drill) | Immutable provenance, independent keys, owner-approved restore only |

Keep trust decisions server side. Monitor redacted outcomes across boundaries. An operator, managed service or browser extension is outside the learner trust domain. Reject unknown identities and unavailable verification. Preserve durable acknowledgements during downstream outages.
