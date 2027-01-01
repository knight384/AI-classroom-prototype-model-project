# Session state transitions

| State | Permitted and denied | Transition and proof | Cookie and learner experience |
|---|---|---|---|
| Signed out | Public login, recovery, eligible registration. Deny private data | Successful provider login or verified callback | No selected active token. Sign in without changing records |
| Active | Owned operations only, deny foreign objects | Claims and backend active status. Refresh, exit or expire | Selected generation. Restore owned history |
| Refreshing | Await verification, no authority from cached UI | Provider success → active, invalid → expired, outage → unavailable | Only original namespace updated. No replay of commands |
| Expired | Reauthenticate, no protected writes | Same-account login → active | Discard stale presentation, reopen saved exam state. Clock continues |
| Recovery-only | Reset form only in Next. Deny ordinary gateway use | Verified recent recovery event, session and subject. Success → fresh same-subject password login or signed out, mismatch → request new link | Short reset selection. No mutation of educational state |
| Ineligible | No protected API operations. Allow exit | Authoritative account check required | Account inactive message. No automatic reprovision to bypass status |
| Verification unavailable | No unverified protected operations | Retry by user after recovery | Distinguish unavailable where known. Do not assume revocation or discard durable receipts |

The matrix defines intended application behavior. Recovery cookies are isolated at the browser boundary. FastAPI also denies explicitly recovery-marked JWTs. Provider-issued access tokens have their own scope. Some provider failures collapse to sign-in prompts. No custom server-side session registry or real tenant verification.
