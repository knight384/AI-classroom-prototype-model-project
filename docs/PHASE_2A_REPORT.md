# Phase 2A production LLM provider

## Scope and development exception

The owner approved Phase 2A development while deferring live Gemini verification, the remaining independent Phase 1 review, and formal Phase 1 CI acceptance. Phase 1 draft PR #1 remains unmerged. Its push and pull request Foundation runs passed. This exception authorizes implementation work and leaves the deferred gates open. [Draft PR #1](https://github.com/knight384/AI-classroom-prototype-model-project/pull/1) · [Phase 1 PR CI](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/46353060421).

The branch starts at the reviewed Phase 1 stabilization commit `258ca71`. Phase 2A adds no classroom agents, production graph, memory, frontend, or additional providers. The primary PDF's async calls, separate system prompts, structured schemas, usage metadata and limited retries inform the adapter. The implementation uses request-local usage and explicit deadlines for concurrency.

## Public contracts

| Contract | Behavior |
| --- | --- |
| `LLMProvider.generate_text(request)` | Asynchronous text result. Rejects empty, blocked, and unfinished responses. |
| `LLMProvider.generate_structured(request, response_model)` | Asynchronous result typed to the supplied Pydantic object model. Sends its JSON schema and validates locally, including required and unexpected fields, nested types and applicable constraints. |
| `GenerationRequest` | User prompt and optional system instruction, model, temperature, token limit and deadline duration. Overrides can tighten shared time and token caps. |
| `GenerationResult[T]` | Typed result and request metadata. The generated value is omitted from object repr. |
| `RequestMetadata` | Provider, requested model, generated request ID, elapsed seconds, retries actually started, outcome, and optional token usage. Input, output, thinking and total are distinct. Missing values remain null and are distinct from zero. |
| `ProviderError` | Sanitized outcome, optional per-request metadata, and a safe message. External task cancellation propagates as `CancelledError`. |
| `open_provider(settings)` | Async context manager that constructs Gemini and closes SDK resources on exit. Inject the protocol into future application code. |

Keep one provider per application or worker lifecycle. The limit covers in-flight SDK attempts per instance. Requests release slots during backoff. Telemetry is per call and contains no prompts, response bodies, exceptions from the SDK, answer keys, or secrets. Usage can be missing even when requests succeed. Structured shape does not establish factual correctness.

## Configuration

| Environment field | Default and purpose |
| --- | --- |
| `LLM_PROVIDER` | `gemini`, the sole supported provider |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite`, validated identifier |
| `GEMINI_API_KEY` | Unset. Required for provider creation. Store in an ignored environment file or process environment. |
| `LLM_TIMEOUT_SECONDS` | 30, overall ceiling including queueing and retries |
| `LLM_MAX_RETRIES` | 2 additional attempts |
| `LLM_RETRY_BACKOFF_SECONDS` | 0.25, exponential jitter base |
| `LLM_TEMPERATURE` | 0.3, configurable from 0 through 2 |
| `LLM_MAX_OUTPUT_TOKENS` | 512, output ceiling per attempt |
| `LLM_MAX_CONCURRENCY` | 4 in-flight attempts per provider instance |

## Error and retry policy

The adapter owns the retry policy. Google SDK retries are set to a single attempt. Transient rate limits, temporary unavailability, network errors and upstream timeouts can retry. Exponential full jitter stops growing at 10 seconds. Valid Retry-After or Google RetryInfo values act as a minimum delay. If that delay exceeds the remaining budget, return the last upstream failure without another attempt. The overall deadline cancels a pending queue wait, network request or retry sleep. External cancellation propagates and releases the slot.

Authentication, permission, invalid model, invalid request, known exhausted quota, provider refusals, incomplete or empty outputs, invalid JSON and failed schema validation return without retry. Known daily quota evidence is distinguished from a general 429. A general 429 without enough evidence remains a rate limit. Unexpected SDK failures normalize to a provider error. Invalid object schemas detected before execution return an invalid schema error. Model-specific limitations can also surface as a provider invalid request.

## Files and verification

- Added `apps/api/classroom/providers/{contracts,gemini,factory}.py` and the package initializer.
- Extended the existing backend settings and safe `.env.example`.
- Refactored `apps/api/experiments/gemini_smoke.py` to use the production provider with synthetic physics prompts.
- Added `apps/api/tests/test_providers.py` and updated the README, architecture, stack, task, roadmap, and testing documentation. Dependency manifests, lockfiles, and frontend are unchanged.

Run from `apps/api`.

| Command or check | Result |
| --- | --- |
| `uv sync --locked` | Passed with the existing lock. |
| `uv run --locked ruff check .` and `uv run --locked ruff format --check .` | Passed. |
| `uv run --locked pytest -ra` with disposable PostgreSQL DSN | **50 passed in 63.92 seconds**, including 37 provider tests and 13 Phase 1 regressions. Both databases ran restart-recovery and migrations. PostgreSQL used the disposable local 18.7 instance. |
| `uv run --locked python -m experiments.gemini_smoke` | Blocked before any provider request. `GEMINI_API_KEY` was unavailable. |
| Publication scan | Passed. Scanned staged paths and credential patterns, verified example secrets are empty, and checked documentation links. |

## Limitations and next gate

Live model access, service-side schema support for the selected model, and billed token reporting still require the credentialed smoke run. Local validation enforces model constraints even where Gemini's schema subset does not. Token metadata covers the response attached to the request result. It cannot recover usage for an ambiguous network failure. Limits are per instance and require external coordination for a global quota. The initial adapter is non-streaming.

The provider boundary is available for Phase 2B after review and separate authorization. Live Gemini remains a verification gate. Phase 2B has not started.
