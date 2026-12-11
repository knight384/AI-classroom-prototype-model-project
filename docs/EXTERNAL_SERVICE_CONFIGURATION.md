# External service configuration

Configure the trusted backend origin and web app origin separately. Supabase supplies the public project URL and publishable key to the web client. The API verifies JWT issuer, audience, signature and expiry against the configured project. Keep test signups disabled outside the disposable authentication fixture. [Supabase setup](SUPABASE_AUTH_SETUP.md) · [Web configuration](../apps/web/.env.example)

Supply the Gemini credential only to the backend or authorized worker. Select the model and provider through environment settings. Configure timeout, output limit, retry and concurrency bounds before synthetic live verification. Worker signing material, database credentials and private storage belong in server-side configuration. [API configuration](../apps/api/.env.example) · [Worker operations](WORKER_OPERATIONS_GUIDE.md)

Live Gemini and Supabase acceptance and physical voice verification remain open. Browser-local speech requires device permission and a supported local language model. [Voice guide](VOICE_AND_AUDIO_GUIDE.md)
