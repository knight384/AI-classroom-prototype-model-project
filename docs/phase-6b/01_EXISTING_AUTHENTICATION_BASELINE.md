# Authentication baseline · PR #53

Review target e0d726bcb07cd858a8ccf2cf68d311a0b9aa2976. Paths use A for apps/api/classroom, W for apps/web/src and T for apps/api/tests. Retain the [6A audit](../phase-6a/06_AUTHENTICATION_AND_SESSION_SECURITY_AUDIT.md) and [3A context](../PHASE_3A_REPORT.md).

| Boundary | Prior implementation | Change or remaining risk |
|---|---|---|
| W/app/auth/actions.ts and W/components/auth-form.tsx | Origin check, generic messages, development registration, local sign-out | R01 recovery binding, R02 form feedback, R03 explicit local cleanup |
| W/app/auth/callback/[purpose]/route.ts | PKCE and recovery redirect type, marker matched subject only | Hold new session cookies until purpose and claims checked |
| W/lib/supabase.ts, auth-server.ts and W/proxy.ts | SSR HttpOnly cookies, claims refresh, no-store, session names shared between logins, exam paths omitted | R03 generation-specific refresh writes, duplicate header check, exam matcher and secure transport configuration |
| W/app/account/page.tsx, W/app/(workspace)/layout.tsx, W/app/api/classroom/[...segments]/route.ts | Claims, account API, scoped preference identity, allowlisted requests | Preserve eligibility and distinguish retryable verification errors |
| A/auth.py, config.py and http/account.py | Verified JWT, provision by subject, active account | Stabilize key-service outage classification and restrict UUID representation |
| W/components/workspace/preferences.tsx, shell.tsx and mock-exams.tsx | Abort stale preferences, clear on withdrawal, server exam history | Ended workspace hides content and supports fixed exam return |

No live tenant or exploit testing. Source observations and synthetic regressions establish local behavior only.
