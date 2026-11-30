# HTTP API specification

Planned OpenAPI contract. Next.js forwards same-origin authenticated requests with a Supabase bearer token to FastAPI. FastAPI derives owner from the verified subject. All IDs exposed to clients are opaque UUIDs. Return authenticated data with `Cache-Control: private, no-store`.

| Method and path | Input | Success |
| --- | --- | --- |
| GET /health/live | None | 200 process health |
| GET /health/ready | None | 200 or 503 minimal readiness |
| GET /v1/topics | No body | 200 reviewed topic IDs, labels and descriptions |
| POST /v1/lessons | `{topic_id}`, Idempotency-Key | 202 with lesson ID, status and Location |
| GET /v1/lessons | Optional cursor, limit 1–50, default 20 | 200 with newest-first lesson summaries and next cursor |
| GET /v1/lessons/{id} | No body | 200 with status and fields allowed for that state |
| POST /v1/lessons/{id}/submission | Idempotency-Key and submission body | 202 with submission ID, lesson ID and status |
| POST /v1/lessons/{id}/retry | Idempotency-Key | 202 for retryable preparation or scoring failure |
| GET /v1/me/memory | Optional cursor, limit 1–50, default 20 | 200 with tentative observations and next cursor |
| DELETE /v1/me/memory | Idempotency-Key | 202 with operation ID after disabling recall for old epoch |
| GET /v1/me/memory/operations/{id} | No body | 200 cleanup status pending, complete or needs_retry |

Submission body has `gate_token` and `answers` as three objects with `question_id` and `choice` in A–D. Derive the opaque gate token from the persisted random gate ID, lesson ID, owner, and expiry using a versioned server-side MAC. Verify it against the current gate so reload can reissue the same valid token. Require exact ID-set equality, no duplicates, valid current gate and correct owner. Bind each key to authenticated owner, operation and resource. Return the original acknowledgment for identical retries and 409 for key reuse with a different body. Successful acceptance is permanent until normal retention or erasure.

| Status | Extra fields |
| --- | --- |
| queued, generating | Stage and suggested polling interval |
| awaiting_answers | Explanation, doubts and replies, gate token, three question IDs, prompts and labeled options |
| scoring | Submission ID and safe progress status |
| completed | Immutable score, per-question selected/correct choice, feedback status and any approved note, plus lesson content |
| failed | Safe reason code, failing stage, whether retry is allowed |
| expired | Safe reason code and action to begin a new lesson |

Retry uses the existing lesson only when the failure is safely resumable, and uses the existing durable submission for scoring. Once a submitted gate is consumed, completed retries of the same command replay the original acknowledgment. Refresh the lesson on 409. Stop polling at an actionable or terminal state. Back off during failures and honor Retry-After.

Errors use `{code, message, request_id, field_errors?}`. Return 401 for invalid/missing auth, 404 for missing or cross-owner resources, 409 for stale or conflicting operations, 422 for failed input validation, 429 for application limit, and 503 for unavailable service. Strip validation input values from errors. Never serialize raw graph, provider or database objects.
