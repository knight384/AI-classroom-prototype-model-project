# Live verification protocol

Use an owner-authorized disposable project and synthetic identity only. Record region, permitted model, data processor terms, request ceiling, currency, stop amount, operator and expiration before enabling any request. Stop on unexpected billing or personal data. Store credentials outside Git. Disable tracing.

1. Run the existing Gemini smoke module after approval. Capture sanitized model identifier, usage, latency, validation, errors and billed units. Run the reviewed fixtures for each role and resource type. Reopen a paused quiz, submit a known error and verify fresh targeted retesting in a second lesson.
2. In the restricted Supabase project verify invite and verification, PKCE, refresh, logout, reset, disabled and revoked identities, key rotation and cross-account denial. Restore closed admission and remove fixtures. [Authentication guide](SUPABASE_AUTH_SETUP.md)
3. Record physical recognition and playback per device. [Device checklist](VOICE_AND_AUDIO_GUIDE.md)

## Authorized operator steps

Keep all commands below on hold until the project, synthetic data boundary, expiration and cost limit have written approval. In a fresh PowerShell session, supply GEMINI_API_KEY and GEMINI_MODEL through the approved server secret environment. Verify the exact model with the project operator first. Do not echo either secret or dump the environment. Run in apps/api with the locked environment.

```powershell
$env:LLM_PROVIDER = 'gemini'
$env:LLM_MAX_RETRIES = '0'
$env:LLM_TIMEOUT_SECONDS = '30'
uv run --locked python -m experiments.gemini_smoke
$LASTEXITCODE
```

The smoke module requests one explanation and one structured SI unit response. Require exit 0, ampere and A validation and token counts for both. Zero application retries does not guarantee a hard transport or billing limit. Confirm request totals and charges separately. Stop on missing usage or unexpected project activity. Only then run the separately budgeted two-lesson workflow. Do not retain text or tokens in reports.

For Supabase follow the [exact callbacks and configuration](SUPABASE_AUTH_SETUP.md). Configure matching SUPABASE_URL and NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY and AUTH_APP_ORIGIN. Use two independent profiles with approved synthetic mailboxes. In profile A create a private lesson, document and deck. Repeat reads and mutations from B using the same resource IDs through the signed gateway. Require denied access with no data, then confirm A still owns unchanged records. Check logout, token expiry and refresh separately, including session renewal after key rotation. No key rotation without separate project administration authorization. Clear accounts and fixtures under the approved deletion plan.

Run the [local device protocol](VOICE_AND_AUDIO_GUIDE.md) separately on Windows Chrome and Edge. Test denial before grant, unavailable language pack, silence, cancellation, transcript edit before explicit send, navigation, audio interruption and reduced motion. Verify local-only fallback with cloud recognition disabled. Record observed audio and indicators independently.

For each run retain build SHA, UTC time, operator, environment alias, case, expected and observed behavior, sanitized error class, duration, usage, budget impact, cleanup and reviewer decision. Mark unavailable capabilities blocked. Omit cookies, authorization headers, raw transcripts and response bodies.
