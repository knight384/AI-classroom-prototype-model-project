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

## Disposable Docker Desktop verification only

Use the separate infra/drill runner from outputs in a Docker-authorized Windows PowerShell terminal on the verified machine. Use a private workstation with no untrusted local users. The existing sibling test copy and Chromium cache were verified against the checked-out web sources. No staging .env or external credentials are needed. Do not paste environment files or private Docker logs.

```powershell
$env:DRILL_WEB_TESTS = (Resolve-Path ../work/phase3m-final-web).Path
$env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path ../work/playwright-browsers).Path
$python = (Resolve-Path apps/api/.venv/Scripts/python.exe).Path
& $python infra/drill/run.py --check
if ($LASTEXITCODE) { throw "Configuration failed" }
& $python infra/drill/run.py --run
if ($LASTEXITCODE) { throw "Inspect the last completed step and project label" }
```

On another checkout install the locked frontend and Playwright Chromium locally, leave DRILL_WEB_TESTS unset and use the default Playwright cache. The runner selects desktop-linux explicitly, prints the classdr project ID and an available loopback port, samples current resource consumption and checks for name collisions before building. The API and worker share the staging API recipe. A separate test image adds locked dev dependencies. Only the drill mounts fixture modules and synthetic authentication. The development API verifies signed test tokens from a runtime public key. Do not use these fixtures on a shared service. The ephemeral credentials grant access to disposable data only.

Expect seven containers, two dedicated networks and one new data volume. DB, both serial initializers, API, one worker and web remain internal. Only ingress joins the additional project bridge. It reuses the Node image and forwards unchanged TCP traffic to web:3000. Only its port 3000 is published on the selected Windows 127.0.0.1 port. In Compose status look for the host mapping on ingress. The web row itself can legitimately say 3000/tcp.

The check command only renders configuration. The run command inspects the running ingress binding after startup and again just before Playwright. Each check requires exactly the requested IPv4 loopback binding and a direct host HTTP 200 with expected HTML at / and /auth/login. No proxy or redirect is followed. Transport retries are bounded to 20 seconds per route. The same port sets AUTH_APP_ORIGIN and BROWSER_WEB_PORT. A failed check prevents Playwright from running. Do not substitute a different port or open a wildcard host binding.

On failure inspect logs/drill/PROJECT_ID.json in the repository. The runner saves the stage, expected origin, effective port map, selected service status fields and a safe failure class or exit code before cleanup. Do not share raw inspect output, environment files, cookies, private traces or credentials.

 Inspect image identifiers and non-root users. The local runner checks worker admission contention without running another worker, graceful stop, a local console alert, database outage and reconnection, API restart and signed Playwright scenarios. Its alert is part of the drill only. Health checks sample the worker admission heartbeat even when no jobs exist. Collect elapsed seconds, stats and aggregated job times locally. No image push or external alerts.

The finally block runs project-specific Compose down with volumes and removes only uniquely tagged images with matching labels. Shared cache and PostgreSQL base images remain. After abnormal interruption inspect docker ps -a, docker volume ls and docker network ls using --filter "label=com.docker.compose.project=EXACT_DRILL_ID". Inspect image tags with docker image ls --filter "label=classroom.drill=EXACT_DRILL_ID". Verify each resource label and exact project ID against the run log before any manual cleanup. Never prune globally. Do not touch another project's resources. A stopped drill without completed teardown is an unresolved cleanup task.
