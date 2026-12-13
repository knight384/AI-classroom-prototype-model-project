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

## Separate service signals

Probe GET /health/live for HTTP process availability and GET /health/ready for configured classroom reads and access to the quiz and receipt tables. GET /health/queue separately returns 503 on missing prerequisites, SQL failure, two-second timeout, an expired running lease or unclaimed due work overdue by one configured worker lease (default 60 seconds). It exposes no payloads, identifiers or counts. Queue 200 only means no such stall was observed. Future retries and idle queues do not prove worker availability. Monitor the sole worker process separately. Do not restart a healthy API or start a second worker on queue alarms.

On degradation pause new generation admission operationally, preserve receipts, confirm database connectivity and verify that the old graph worker is stopped before replacement. Check job recovery and the latest confirmed submission before reopening. Never clear job tables. Escalate sustained backlog or repeated provider errors to the operations owner. Alert delivery and hard admission controls still require staging verification.
