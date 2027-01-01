# Owner-approved engineering policy

The owner approved these engineering targets. No live values were read or modified. The alternatives below remain historical tradeoffs.

| Decision | Approved target | Alternative and consequence |
|---|---|---|
| JWT | 15 minutes, aim for no longer residual access after revocation, subject to clock allowance | Shorter reduces exposure but increases refresh load. Longer extends residual bearer validity |
| Inactivity | 30 minutes, review extended reading and accessibility | Longer improves continuity at unattended-device risk. Provider measures refresh inactivity, not keyboard activity |
| Absolute | 12 hours | Shorter interrupts more classes. Never reset exam deadlines |
| Logout | Terminate the current session by default. Separate explicit, confirmed global action | Global default disrupts concurrent devices and does not instantly revoke JWTs |
| MFA | Mandatory for privileged access before live use. Optional accessible learner enrollment | Mandatory learner enrollment requires support and recovery review |
| Sensitive operations | Recent verified intent plus provider-supported step-up where appropriate | Defer new sensitive actions until freshness can be proved. Fail closed on unavailable verification |

Supabase documents Pro or higher for managed time-box and inactivity controls. Enforcement is evaluated at refresh, with potentially remaining JWT lifetime. Confirm plan, provider limits and actual configuration before accepting any window. Do not treat local countdowns as controls. Test network interruption and reauthentication through the full adjusted exam duration. Live tenant access and costs require separate authorization.

## Enforcement boundaries

* Fifteen minutes applies to a single access token. The API checks its signed expiration. No claim about actual tenant lifetime. Logout requests refresh revocation and clears local credentials. A copied JWT may continue working until expiration.
* Thirty minutes applies to application inactivity. Define meaningful learner events with accessibility review and require trusted enforcement before adoption. Reading, assistive technology, passive polling and token refresh need separate treatment. Provider refresh inactivity measures time since refresh. It cannot independently enforce learner inactivity.
* Twelve hours is the absolute session target across refreshes. Never derive session age from the latest access token issue time. Neither timer currently has an authoritative local enforcement mechanism. No new session store authorized.
* Application eligibility is a separate API check on the verified learner. Reject unavailable required evidence. Reserve sensitive actions for fresh verified intent or appropriate step-up. Recovery has a local freshness check. General step-up, both MFA pathways and global logout await verified integration.

See [managed session limits](https://supabase.com/docs/guides/auth/sessions) and [logout scopes](https://supabase.com/docs/guides/auth/signout). Validate effective windows, renewal and the access-token tail before relying on either provider timer. No subscription approval.
