# Phase 3C implementation report

Phase 3C uses `feature/phase-3c-classroom-api` based on `bbee51d`, the verified Phase 3B merge through PR #11. The draft PR base is `main`.

## Implementation

- FastAPI serves public liveness/readiness and the authenticated account, topics, lesson history, lesson detail, submission, retry, memory and cleanup-operation contracts. Legacy health aliases remain available.
- Revision `0005_classroom_transport` adds gate data, indexes for bounded owner paging and command accounting, and compatibility with retry receipts. Gate validation, deterministic score, resume job and idempotency remain inside the owner transaction.
- The Next.js handler forwards a verified Supabase session token through an allowlisted same-origin route. It validates mutation origins, applies body and response limits and forwards normalized errors and polling headers. The frontend client uses generated OpenAPI types and cancellable polling.
- Keyset cursors are encrypted and scoped to the learner, resource and current memory epoch when relevant. Pre-completion reads exclude correct choices. Recovery-required scoring failures retain aggregate scores without fabricating content.
- The worker remains separate and has one graph writer per business database. Phase 3D can consume these contracts after review and separate authorization.

## Verification

| Check | Result |
| --- | --- |
| Pre-change backend baseline | 205 passed, 0 failed, 0 skipped in 1437.70 seconds against SQLite and PostgreSQL. The six pre-change Chromium tests also passed. |
| Final backend and API-to-worker integration | One full SQLite and PostgreSQL run produced 208 passed, 1 failed, 0 skipped in 1847.88 seconds. All four new API-to-worker cases passed. The existing SQLite subprocess recovery test raised TimeoutExpired during resume with a reported negative remaining-time budget. The isolated rerun passed unchanged in 76.80 seconds. All 209 cases passed across the full run and retry. A second all-green full run was not performed. |
| Frontend | Strict npm ci succeeded in a fresh Windows directory. ESLint, TypeScript, Next.js production build and all 9 Chromium tests passed (0 failed, 0 skipped in 19.8 seconds). The known in-place EPERM lock on the existing checkout remains separate. |
| Other checks | Locked Python setup, Ruff lint and format, OpenAPI and generated TypeScript consistency, and the sandbox gateway configuration smoke passed. npm and 74 locked PyPI versions reported zero known vulnerabilities. Credential patterns, restricted files, whitespace and 91 relative documentation links passed. |
| Live Gemini and Supabase | Deferred under the existing development exception. No live request was classified as verified. |
| Publication | Sandbox GitHub CLI returned HTTP 401. Branch publication and remote CI remain pending. |

See the [Classroom API guide](CLASSROOM_API_GUIDE.md) for the three operation diagrams, schema behavior and PowerShell startup. Live verification, educational accuracy and independent review remain open. Distributed checkpoint fencing, operations hardening and enrollment approvals remain separate. No future learning resource endpoints were added.
