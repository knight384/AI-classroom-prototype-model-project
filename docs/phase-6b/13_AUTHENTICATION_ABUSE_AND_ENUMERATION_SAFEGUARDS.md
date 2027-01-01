# Authentication abuse

Registration remains opt-in only during development. W/app/auth/actions.ts retains generic email confirmation and recovery responses and a common invalid login message. W/lib/supabase.ts restricts forwarded error detail and caps a provider fetch at five seconds. Network or service errors may be distinguishable from invalid credentials. No statistical timing resistance claimed.

The JWT lookup cooldown and bounded upstream calls do not constitute credential stuffing defense. Supabase rate limits, mail delivery configuration and tenant signup rules remain unverified. In 6D coordinate trusted network, account surrogate and global budgets with the provider, accessible challenges and shared-campus fairness. Preserve legitimate refresh and receipt reads. Use offline policy simulation with bounded synthetic events, never live account attempts. No competing limiter or paid service introduced.
