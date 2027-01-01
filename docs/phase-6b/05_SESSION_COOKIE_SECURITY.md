# Browser session cookies

W/lib/supabase.ts configures HttpOnly, SameSite Lax, host-only path / and Secure on HTTPS. Plain loopback origins require explicit development APP_ENV. Staging and production require an HTTPS app origin. Reject ambiguous repeated auth cookie names when visible in the raw request. Framework or ingress normalization must be verified separately.

Each new login or valid callback chooses a random generation. The session selector references it and the SSR adapter maps only the selected token chunks. New tokens are staged until explicit installation. PKCE verifiers remain separate. Logout clears known token chunks and recovery material and writes a signed-out selector. The active/out selector uses a 400-day browser storage ceiling, not an authorization lifetime. Recovery selector and binding last at most ten minutes. Provider and cookie expiration remain independent.

A selector is routing metadata only. Changing it cannot sign credentials. Legacy unprefixed cookies are read only when the selector is absent. Verify legacy migration, cookie eviction, name limits and browser cleanup under real devices. An out-of-order response can leave an ignored cookie. Do not infer physical erasure or protection against an already stolen bearer. No browser-readable token store added.

## Closeout review

Validate selector format and reject malformed chunk suffixes, missing predecessors, mixed whole and chunked forms and duplicate names before SDK access. Recovery cookies now carry a distinct reset prefix. The wire selector has no independent authority. Selection still requires valid credentials. Rewriting a selector alone cannot manufacture them. Possession of an old complete bearer or session remains a separate replay risk.

Three sign-in / sign-out cycles checked one synthetic token per active login and zero at logout. Two parallel requests refreshed within one namespace. A simulated late cookie stayed ignored after exit and another login. This bounds the observed cases only. Inactive cookies arriving after cleanup may persist until another explicit cleanup or eviction. A malformed request may be denied before the logout action, requiring site-data clearance. Test real split tokens, intermediary normalization, browser quotas and stale-cookie reintroduction with a managed provider.
