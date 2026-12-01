# Stack and verification

## Phase 1 resolution

The implementation uses Python 3.12.14, Node.js 24.15.0, npm 11.12.1 and uv 0.12.21 on Windows. The Python runtime bundles SQLite 3.53.1. The frontend uses TypeScript 5.9.3 because openapi-typescript 7.13.0 declares a TypeScript 5 peer contract. SQLAlchemy is installed with its asyncio extra. Stabilization uses ESLint 10.15.0 with the standalone Next 16.4.6 plugin, React Hooks 7.1.1, and typescript-eslint 8.74.0. The Next preset bundles import, JSX accessibility and general React plugins whose published peers exclude ESLint 10. The current lint configuration retains Next Core Web Vitals, Hooks and TypeScript rules. Use browser accessibility checks as specified in the testing plan. See [ESLint support](https://eslint.org/version-support/) and [Next lint configuration](https://nextjs.org/docs/app/api-reference/config/eslint). The exact resolved dependency graphs are in the lockfiles. The original candidates below record the design research. See [Phase 1 report](PHASE_1_REPORT.md) for execution results.

Public documentation and publisher release artifacts checked on 30 November 2026. These are candidates for dependency resolution. A published version does not establish that the combined lockfile or deployment works.

| Area | Candidate and evidence |
| --- | --- |
| Frontend | [Next.js 16.4.6](https://github.com/vercel/next.js/releases/tag/v16.4.6), [React 19.3.0](https://react.dev/versions), [TypeScript 6.0.3](https://github.com/microsoft/TypeScript/releases/tag/v6.0.3). Next 16 requires Node 20.9+ and TypeScript 5.1+. See the [upgrade guide](https://nextjs.org/docs/app/guides/upgrading/version-16). |
| UI | [Tailwind 4.3.5](https://github.com/tailwindlabs/tailwindcss/releases/tag/v4.3.5) is published. Validate the starter's 4.3.3 first. [shadcn CLI 4.23.1](https://github.com/shadcn-ui/ui/releases) and [Tailwind 4 integration](https://ui.shadcn.com/docs/tailwind-v4). Commit generated components as project source. |
| JS runtime | [Node 24.22.3](https://nodejs.org/en/blog/release/v24.22.3) on the 24 LTS line and [npm 11.21.3](https://github.com/npm/cli/releases). |
| Python runtime | [CPython 3.13](https://devguide.python.org/versions/) and [uv 0.13.10](https://github.com/astral-sh/uv/releases). Tutorial uses Python 3.12. Resolve the current security patch and verify container/runtime parity. |
| API and persistence | [FastAPI 0.165.0](https://pypi.org/project/fastapi/0.165.0/), [Pydantic 2.14.4](https://pypi.org/project/pydantic/2.14.4/), [SQLAlchemy 2.1.9](https://pypi.org/project/SQLAlchemy/2.1.9/), [Alembic 1.20.1](https://pypi.org/project/alembic/1.20.1/), [psycopg 3.3.9](https://pypi.org/project/psycopg/3.3.9/). Resolve the async SQLite driver in phase 1. |
| Orchestration | [LangGraph 1.2.24](https://pypi.org/project/langgraph/1.2.24/), [SQLite saver 3.1.3](https://pypi.org/project/langgraph-checkpoint-sqlite/3.1.3/), [Postgres saver 3.2.1](https://pypi.org/project/langgraph-checkpoint-postgres/3.2.1/). |
| Provider | [Google Gen AI 3.6.1](https://pypi.org/project/google-genai/3.6.1/). PDF's [python-dotenv 1.2.4](https://pypi.org/project/python-dotenv/1.2.4/) exists. Use explicit environment configuration, with dotenv limited to local development if needed. |
| Databases | [SQLite 3.54.1 upstream](https://www.sqlite.org/releaselog/current.html). Record actual `sqlite3.sqlite_version` from the selected Python runtime. Target [PostgreSQL 18.7](https://www.postgresql.org/support/versioning/) subject to host support. [pgvector 0.8.7 upstream](https://github.com/pgvector/pgvector) is future work. |
| Auth | [Supabase JS 2.119.2](https://github.com/supabase/supabase-js/releases/tag/v2.119.2), [Supabase SSR 0.12.7](https://github.com/supabase/ssr/releases), and [Supabase JWT guidance](https://supabase.com/docs/guides/auth/jwts). Resolve the verification library and crypto extras during integration. |
| Delivery | [Git 2.54.0](https://github.com/git/git/tags), [Docker Engine 29.10.1](https://docs.docker.com/engine/release-notes/29/) and [Compose 5.8.1](https://github.com/docker/compose/releases/tag/v5.8.1). Confirm installed Docker Desktop bundle on Windows and pin tested container images. |

## Phase 2A provider

The provider uses the locked Google Gen AI 3.6.1 SDK and its HTTPX2 transport dependency. Pydantic derives response schemas and performs strict local validation. SDK retries are disabled in favor of the adapter deadline and retry policy. No dependency manifest or lockfile changes were needed. Default model access remains a credentialed verification step. See [Gemini structured output](https://aistudio.google.com/docs/structured-output) and the [Phase 2A report](PHASE_2A_REPORT.md).

## Gemini and API verification

Google documents [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite), the PDF model, as the first candidate. Compare against stable [gemini-3.8-flash](https://aistudio.google.com/docs/models/gemini-3.8-flash) with the same physics fixtures if quality warrants. The latter rejects the PDF's minimal thinking setting. Set model and capabilities from validated application settings. The Google adapter can use the SDK's async generate-content method with structured output, followed by domain validation. See [structured output](https://aistudio.google.com/docs/structured-output), [model discovery](https://aistudio.google.com/api-reference/models), and [deprecations](https://aistudio.google.com/docs/deprecations).

Use `StateGraph.add_edge` and a list-form join, `interrupt`, `Command(resume=...)`, and an async saver. Verify versioned result shape when reading the interrupt. Use FastAPI lifespan for pools and provider resources and use HTTPBearer only to extract the token. Verify Supabase issuer, audience, signature and claim requirements explicitly. See [LangGraph checkpointer API](https://reference.langchain.com/python/langgraph/checkpoints), [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/#lifespan), [FastAPI HTTPBearer](https://fastapi.tiangolo.com/reference/security/#fastapi.security.HTTPBearer), and [Supabase SSR client setup](https://supabase.com/docs/guides/auth/server-side/creating-a-client).

Phase 1 must resolve both lockfiles, import and build on target CI, verify both checkpoint backends and adapter shapes, and run a credentialed synthetic model discovery/text/schema smoke against the intended project when credentials are available. Project entitlement, billing tier, quotas, regional access, full toolchain compatibility, current managed PostgreSQL/pgvector support, and model response quality have yet to be verified. Record blocked live checks explicitly and complete them before declaring the related integration ready.


## Phase 3A authentication

Phase 3A adds @supabase/ssr 0.12.7 and @supabase/supabase-js 2.120.0 alongside Next.js 16.4.6 and React 19.3.0, and uses PyJWT 2.15.1 with cryptography on Python 3.12 and HTTPX for bounded asynchronous JWKS fetches. See the [Supabase SSR guide](https://supabase.com/docs/guides/auth/server-side/creating-a-client?framework=nextjs) and [PyJWT API](https://pyjwt.readthedocs.io/en/stable/api.html).
