# Phase 3A authentication report

Phase 3A was authorized under the existing deferred-verification exception. The feature branch `feature/phase-3a-authentication` is based on `f52b254`, which merged Phase 2F through PR #9 and includes `ebaa1ff`.

## Authentication flow

```mermaid
flowchart LR
    Browser[Browser form] -->|Bounded same-origin action| Next[Next.js server action]
    Next -->|Email or PKCE exchange| Supabase[Supabase Auth]
    Supabase --> Next
    Next -->|HttpOnly session cookies| Browser
    Browser -->|Account request| Proxy[Next.js session refresh]
    Proxy --> Page[Server account page verifies claims]
    Page -->|Bearer access token| API[FastAPI GET /v1/me]
    API -->|Asymmetric key verification| JWKS[Fixed Supabase JWKS]
    API -->|Verified UUID only| DB[Idempotent learner provision]
    DB -->|Safe account state| API
```

The API checks the signature, ES256 or RS256 allowlist, trusted issuer, audience, expiry, applicable not-before, key ID, UUID subject and authenticated role. The JWKS cache serializes refreshes, limits fetching and response size, and rejects expiry during an outage. Status checks use the existing learner row. Migration 0003 adds active/inactive state without changing ownership or memory semantics. Next refreshes cookies with Proxy, runs account actions on the server, checks the explicit origin, and uses fixed callback destinations. Login, registration, recovery and logout use Supabase. Protected data uses private/no-store headers.

Changes cover the verifier, API account router, settings, learner provisioning, migration, Next session and auth pages, browser and backend tests, OpenAPI and generated client types, example environment, dependency lockfiles and setup documentation. Supabase SSR 0.12.7, Supabase JS 2.120.0 and PyJWT 2.15.1 fit the existing Next.js 16.4.6 and FastAPI 0.165.0 / Python 3.12 stack. Playwright 1.65.1 is development-only. The UI retains the project's shadcn/ui and Tailwind foundation. The Astryx lookup could read guidance but its template cache could not be installed.

## Verification

| Check | Actual result |
| --- | --- |
| Locked Python install and Ruff | Passed with Python 3.12.14. |
| Full pytest | 188 passed, 0 failed, 0 skipped in 138.90 s. SQLite and disposable PostgreSQL 18.7 were enabled. Includes the prior 172 cases, new signed-token and concurrent account tests, migrations and drift checks. |
| npm and dependency security | Strict npm ci passed before the Playwright addition. The final dependency set installed with npm install and npm audit reported zero vulnerabilities. The final in-place clean reinstall hit Windows EPERM on the Next.js native module. An offline clean-room retry lacked a cached tarball. |
| Web lint, type checking and production build | Passed with Next.js 16.4.6. |
| Browser and HTTP checks | 6 passed, 0 failed, 0 skipped in 12.6 s with Chromium and the test-only provider. An additional production HTTP smoke verified the configuration-required screen and no-store headers with no provider configuration. |
| OpenAPI and publication hygiene | Regenerated API and web contracts. Checked 74 relative Markdown links across 24 documents. Staged secret-pattern, forbidden-file and whitespace checks passed. |
| Python vulnerability scan | Checked all 74 locked registry versions using PyPI advisory metadata. No published vulnerabilities were reported. |
| Live Supabase | Blocked. No configured authorized project or test account was available. No external signup, email delivery, token exchange or project modification occurred. |
| GitHub | Sandbox GitHub CLI returned HTTP 401. Publish as a draft against `main` after authenticating from Windows. |

## Readiness

Use the [setup guide](SUPABASE_AUTH_SETUP.md) for configuration and an opt-in synthetic live test. Production enrollment is closed. Auth-independent Phase 2 gates remain open for live Gemini, educational quality and independent implementation review. Phase 3B can use the verified principal contract after review and separate authorization. It still needs durable commands, worker authorization, leasing and fencing. This slice has no classroom HTTP endpoints or production workers. Complete provider and business-account erasure, backup deletion, rate limits, consent and privacy reviews remain required before an enrollment decision.
