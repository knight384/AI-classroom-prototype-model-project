# Standards traceability · local review 2027-01-01

Proposed [OWASP ASVS 5.0.0](https://owasp.org/www-project-application-security-verification-standard/) Level 2 family mapping. No independent conformance, certification or item-level completion. Preserve the [6A crosswalk](../phase-6a/15_OWASP_REQUIREMENTS_TRACEABILITY_MATRIX.md).

| Area | Risk and local proof | Remaining |
|---|---|---|
| V6 Authentication | R01/R02, tests/browser/auth.spec.ts and session.spec.ts, PKCE validation | Live reset links, provider recovery and enrollment |
| V7 Session management | R03, selector and logout checks in session.spec.ts | Managed refresh, revocation enforcement, multiple devices |
| V8 Authorization | R04, T/test_auth.py and T/test_classroom_api.py | Exhaustive nested ownership and database policy in 6C |
| V9 Self-contained tokens | R03, A/auth.py and timeout/rotation tests | Real rotation, expiry and provider claims |
| Browser controls and data protection | R03/R12, Origin tests, proxy, gateway and redaction checks | Edge cache, header normalization, CSP, TLS, operator logs |

Official references reviewed for this scope:

* [OWASP authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725) for cookie controls, trusted algorithms, issuer and audience.
* [Supabase Auth](https://supabase.com/docs/guides/auth), [sessions](https://supabase.com/docs/guides/auth/sessions), [sign-out](https://supabase.com/docs/guides/auth/signout), [PKCE](https://supabase.com/docs/guides/auth/sessions/pkce-flow), [JWT fields](https://supabase.com/docs/guides/auth/jwt-fields), [MFA](https://supabase.com/docs/guides/auth/auth-mfa) and [rate limits](https://supabase.com/docs/guides/auth/rate-limits). Managed docs evolve independently of SSR 0.12.7 and supabase-js 2.120.0. Confirm actual claims and tenant features separately.
* [Next.js server authentication](https://nextjs.org/docs/app/guides/authentication) for Next 16.4.6 and [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/) for FastAPI 0.165.0. The application supplies its own authorization checks on top of framework primitives.

### Targeted evidence update

| Requirement | Evidence and limits |
|---|---|
| Session termination, R03 | [Local session checks](09_LOGOUT_AND_REVOCATION_SECURITY.md#targeted-logout-investigation). Normal and provider-error withdrawal, overlapping refresh, reload, Back, late response and cross-tab checks. No proof of managed revocation or instant bearer expiry |
| Recovery, R01 | Rejected selector manipulation and copied recovery credentials. API rejected invalid, expired and recovery-marked JWTs. Fresh same-subject login required for ordinary use after reset. Managed claim and replay behavior open |
| Learner separation, R04/R12 | A to B late-cookie and foreign page denial, cancelled reads and stale-source tests. [Lifecycle evidence](16_SECURITY_AND_FUNCTIONAL_REGRESSION_REPORT.md#document-lifecycle). Independent verification remains open |
