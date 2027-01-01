# Isolation review

| Risk | Control and evidence |
|---|---|
| Owner spoofing | No owner parameter. Verified bearer determines the row. Synthetic missing credentials 401, scope substitution 403 and extra owner field 422. Subject digest is a guard, never a credential. |
| Forged write | Existing trusted backend and Origin check, JSON body limit 16,384 bytes at gateway, constrained keys and closed schema. Oversize API case 413. |
| Lost update | Serialized revision checks, duplicate replay and stale rejection tested on both databases. |
| Leakage | No new logs, local storage, shared cache or message carrying settings. Do not publish traces, synthetic service keys or profile digests. |
| Removed pack | Resolve against current grants. Reject unavailable writes. Retain no executable asset address in settings. |

No new provider or privilege required. Live identity provider, privacy, deployment and independent security review remain open.
