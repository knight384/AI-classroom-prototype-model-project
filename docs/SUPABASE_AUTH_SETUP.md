# Supabase Auth setup

Phase 3A adds email/password authentication for synthetic development users and a minimal account page. Request authorization before configuring an external provider project. Use the same Supabase project in web and API. No service-role or secret key is needed.

## Provider settings

1. In an authorized test project, enable email/password and email confirmation. Use a controlled synthetic mailbox, and keep provider enrollment disabled outside approved tests.
2. Activate an ES256 or RS256 JWT signing key. Confirm the public JWKS endpoint shows the expected key ID and algorithm. Legacy HS256 access tokens are denied, so use fresh sessions after switching signers.
3. Configure the project Site URL and allow the exact callback URLs `http://localhost:3000/auth/callback/confirm` and `http://localhost:3000/auth/callback/recovery`. Use HTTPS origins for deployed environments. Preserve Supabase's PKCE code exchange and flow identifier. Keep the email templates using the Supabase confirmation URL, including its redirect target. Use the same browser and hostname as the request to sign up or recover.
4. Obtain the project URL and the `sb_publishable_` key from the provider. Do not use a privileged key.

[Supabase SSR guide](https://supabase.com/docs/guides/auth/server-side/creating-a-client?framework=nextjs) · [JWT signing keys](https://supabase.com/docs/guides/auth/signing-keys) · [Supabase PKCE flow](https://supabase.com/docs/guides/auth/sessions/pkce-flow)

## Windows PowerShell

From the repository root, create local configuration files if they do not already exist.

```powershell
if (-not (Test-Path apps/api/.env)) { Copy-Item apps/api/.env.example apps/api/.env }
if (-not (Test-Path apps/web/.env.local)) { Copy-Item apps/web/.env.example apps/web/.env.local }
```

| File | Fields |
| --- | --- |
| `apps/api/.env` | `SUPABASE_URL` is the HTTPS project origin. `SUPABASE_JWT_ISSUER` and `SUPABASE_JWKS_URL` are optional explicit values that must match `<project>/auth/v1` and `<project>/auth/v1/.well-known/jwks.json`. `SUPABASE_JWT_AUDIENCE` defaults to `authenticated`, `SUPABASE_JWT_ALGORITHMS` to `["ES256","RS256"]`, `SUPABASE_AUTH_TIMEOUT_SECONDS` to 3, and `SUPABASE_JWKS_TTL_SECONDS` to 300. |
| `apps/web/.env.local` | Set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`. Set `AUTH_APP_ORIGIN` to the exact web origin and `BACKEND_API_URL` to the trusted API URL. For synthetic registration only, use `APP_ENV=development` and `AUTH_ENABLE_TEST_SIGNUPS=true`. |

Run each block in a separate PowerShell terminal starting at the repository root.

```powershell
Set-Location apps/api
uv sync --locked
uv run --locked alembic upgrade head
uv run --locked python -m classroom
```

```powershell
Set-Location apps/web
npm.cmd ci --strict-peer-deps
npm.cmd run dev
```

If authentication is unconfigured, the authentication routes describe the required configuration. Health probes remain public.

## Opt-in live verification

Use an existing authorized test project and a synthetic address. Visit `/auth/register`, open the confirmation email in the initiating browser, verify the callback leads to `/account`, and sign out. Sign in with the synthetic credentials and confirm the account page reports an active account. Its server-side request to `GET /v1/me` must succeed before it reports active. Reload and verify one learner row exists for the verified auth UUID. Try one invalid credential set and an expired link. Run forgot-password, open the recovery link in the initiating browser, change the password through `/auth/reset`, and verify sign-in with the new password. Sign out and verify `/account` returns to sign-in. Verify a bare request to the API gets 401. Inspect response status and safe metadata only. Do not copy URLs containing one-time codes, browser cookies, bearer tokens or passwords into reports. Turn off synthetic registration when done.

## Session and identity boundaries

Next manages cookies server-side with HttpOnly, SameSite=Lax and Secure on HTTPS origins. Localhost HTTP is supported for development. The proxy refreshes sessions, verified claims protect pages, and the account page forwards the access token only to the trusted API over HTTPS outside loopback. Server Actions require the configured Origin, accept bounded fields and bodies, and report sanitized feedback. Callback destinations are fixed. Stateless FastAPI access tokens can remain valid until expiry after logout. Supabase controls refresh expiry and session retention.

The provider stores email, credential verifiers, session data and identity metadata. The business database stores the Supabase subject UUID, local account state and existing classroom records. Registration collects email and password only. Memory clearing and account erasure are different operations. Complete identity, memory, assessment, checkpoint and backup deletion workflows and consent/retention approval are future enrollment gates.
