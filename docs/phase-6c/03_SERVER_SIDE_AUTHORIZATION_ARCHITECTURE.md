# 03 Server Side Authorization Architecture

## One chain of authority

1. Next selects a cookie generation, verifies ordinary claims and forwards a bearer through an allowlisted gateway. FastAPI http/account.py checks for a single bearer. SupabaseVerifier checks trusted signing keys, issuer, audience, role, times and subject and rejects marked recovery sessions. Missing verification fails closed.
2. The me handler provisions the verified subject only and checks eligibility. The Owner dependency invokes this gate before protected handlers. Query, path, draft content, UI guide and preference scope cannot supply an alternate principal. Unused query hints may be ignored. Eligibility at request entry is a point-in-time decision.
3. The route chooses the action and the repository checks the owner, parent, state and relevant revision. Missing and foreign targets share denial paths. Repository._owned_write locks the learner using the existing write before checking status, reducing the disablement race between admission and mutation. Explicit retention deletions and invalidation still operate for inactive learners. The internal retention flag must never be populated from request data.
4. A bound lease still requires matching owner, job, kind, lesson, generation, worker, deadline and state. verify_fence independently checks eligibility and applicable epoch. Cleanup alone may clear inactive records. The raw transaction helper is for internal work, not an unrestricted learner entry point.

No additional authorization framework. Ordinary reads remain owner-filtered under request eligibility. No guarantee of cancelling an already transmitted response. Sensitive new actions need independent fresh proof before admission.
