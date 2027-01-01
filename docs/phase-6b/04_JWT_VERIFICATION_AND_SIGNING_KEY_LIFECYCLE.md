# JWT and JWKS lifecycle

A/auth.py SupabaseVerifier verifies a fixed issuer, audience, key type and configured asymmetric algorithms (ES256/RS256 defaults). Reject unsupported JOSE fields, invalid signatures, malformed subject, role other than authenticated and anonymous users. Required claims include exp, iss, aud, sub and role. PyJWT enforces exp and applicable iat/nbf timing. Numeric dates must be integer. The subject now requires a non-nil hyphenated UUID with case-insensitive round trip. Check legacy tenant samples under separate approval.

JWKS reads are limited to 65,536 bytes and 32 keys. Config defaults to three seconds and 300 seconds cache TTL. A lock serializes misses. Previously an unknown key during failed rotation could fall through to invalid credentials on the next request within five seconds despite an unresolved lookup. Track fetch failure until successful refresh. Reject unverifiable keys with unavailable status during cooldown. An unexpired cached trusted key remains usable. After successful retrieval an absent key is invalid. Never extend expired key trust. TTL is unrelated to JWT lifetime.

A/http/account.py separates 401 invalid, 403 inactive and 503 unavailable. T/test_auth.py covers expiry, timing types, signature, subject, role, rotation, simultaneous lookup and a simulated timeout followed by cooldown and recovery. Per-process cache only. No real provider rotation observed.

The API now checks signed AMR when supplied. Deny a recovery entry even in a mixed list and reject malformed lists and method fields. Ordinary tokens without AMR remain compatible with the prior API. Absence of AMR proves neither MFA nor recovery intent. This control depends on reliable provider marking across refresh. Require independent claim checks before live use.
