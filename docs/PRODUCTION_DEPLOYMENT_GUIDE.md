# Private staging runbook

From the project root run the static verifier. After Docker becomes available, supply a private ignored environment file pointing exclusively to new disposable databases. Inspect its targets before running the initialization services. The example file describes required names. Use a unique Compose project and loopback only.

```powershell
./infra/staging/verify.ps1
docker version
$project = "classroom-dr-" + [guid]::NewGuid().ToString("N")
docker compose -p $project --env-file infra/staging/.env -f infra/staging/compose.yaml build
docker compose -p $project --env-file infra/staging/.env -f infra/staging/compose.yaml up -d --wait
docker compose -p $project --env-file infra/staging/.env -f infra/staging/compose.yaml ps
```

Verify migration and checkpoint initializers exited successfully before API and worker admission. Check one worker, health, closed enrollment, private storage access and server-only secrets. Stop on a second worker, lost database guard, leaked content or cross-owner access. Restrict ingress to an approved TLS terminator in private staging. Rotate credentials through the secret store, restart consumers and verify old credentials fail. Keep only aggregate queue depth, oldest lease age, error rates and latency. Alert the designated operator on stale leases, stalled queues or storage exhaustion. External alert routing awaits approval.
