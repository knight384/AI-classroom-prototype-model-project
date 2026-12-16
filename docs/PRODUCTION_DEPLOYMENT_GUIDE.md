# Private staging runbook

## Owner decision of 16 December 2026

Deployment remains blocked. Historical commands below are reference procedures only. Do not invoke Scout or repeat combined recovery during this transition. After 5I validate new artifact identities and approvals before any authorized verification.

[Deferred verification register](DEFERRED_VERIFICATION_REGISTER.md) governs DV01–DV14 after Phase 5. Production and pilot remain **NO-GO**. Continue dependency checks, security regressions and serious vulnerability remediation throughout. One graph worker per database.

## Earlier record

## Candidate evidence after 6c7188f

Both [owner reports](evidence/phase4-candidates.json) confirm encrypted restore, paused and completed application rollback, and nine scoped removals each. Both overall commands exited 1 because Scout remained incomplete. Use only the [scan-only procedure](PHASE_4_CANDIDATE.md). The intermittent native failures remain unexplained. Production and pilot remain NO-GO.

## PR 30 evidence checkpoint

The [verified hardened run](PHASE_4C_REPORT.md) covers signed fixture integration on afb1fb2. Use the [candidate procedure](PHASE_4_CANDIDATE.md) for the rebuilt production images and encrypted recovery to a disposable database with cf69f8f rollback. One-off Scout metadata analysis is authorized only with existing access at no extra charge. Both candidate rehearsals passed recovery and rollback. Advisory results remain incomplete. Keep draft review open until the sanitized report and cleanup have been checked.

Production and pilot remain NO-GO. One graph worker per database. Preserve live Gemini, Supabase, physical voice, independent education, security, privacy, accessibility, capacity, off-host recovery, key management and pilot approval gates. Video remains deferred. Podcast and OCR decisions remain open. No Phase 5 implementation.

## PR 29 hardened runtime verification

From the outputs repository root on the existing Windows host, use Docker Desktop in Linux mode. The following single PowerShell block selects the previously installed matching integration client and Chromium. It does not install software or change Docker contexts. It restores the caller's environment afterwards.

```powershell
$client = $env:DRILL_WEB_TESTS
$browsers = $env:PLAYWRIGHT_BROWSERS_PATH
try {
    $env:DRILL_WEB_TESTS = (Resolve-Path -LiteralPath '..\work\phase3m-final-web' -ErrorAction Stop).Path
    $env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path -LiteralPath '..\work\playwright-browsers' -ErrorAction Stop).Path
    .\apps\api\.venv\Scripts\python.exe .\infra\drill\hardened.py --run
    if ($LASTEXITCODE -ne 0) { throw "Hardened runtime verification failed with exit $LASTEXITCODE" }
} finally {
    $env:DRILL_WEB_TESTS = $client
    $env:PLAYWRIGHT_BROWSERS_PATH = $browsers
}
```

Use --check in place of --run for discovery and configuration only. A successful check does not certify any container. The application inputs must be committed. The controller records the exact checkout SHA and Git archive hash. It builds from the archive, compares the complete integration test tree, package manifests, configuration and three installed Playwright package versions, and requires discovery of exactly 14 cases. It refuses changed app or infrastructure inputs. A new count requires explicit review.

Inspect only the printed logs/drill/PROJECT-runtime.json and the existing sanitized project diagnostics on failure. Never share raw console transcripts, inspect dumps, browser traces, tokens, keys or database content. Require mode run, passed true, finished stage, two successful production probe records, matching service images, 14 expected, no skips or flaky cases, Playwright exit 0, successful project down and all three tag removals. Treat a partial file as incomplete. No global prune or unrelated project operations. If interrupted, review only resources carrying the exact project label.

The controller runs one-shot checks by image ID with no network, mounts or user override, read-only root and all capabilities dropped. Both configured account and positive effective UID are required. The API checks the active Python 3.12 environment, direct dependencies, installed distribution versions against uv.lock, selected test tools, application imports and timezone offsets at local noon 14 December 2026 with both normal and package-only lookup. Web checks Node 24.15.0, production mode, build layout, direct resolution and recursive installed manifests against package-lock.json, including optional Playwright tooling. The API check does not ban the retained uv executable. These checks do not enumerate all OS binaries, hidden layers or vulnerabilities.

The real API image runs migrations and checkpoint initialization. The signed scenarios use a separate deliberately development-enabled fixture for API and worker, plus the production web image with synthetic auth. The controller checks their service identities. The fixture is excluded from production dependency assertions. One graph worker per database, loopback-only ingress and the existing operational checks remain mandatory. The controller does not contact paid services or run an external scanner.

## Image review

The [owner evidence](PHASE_4C_REPORT.md) covers focused 2/2, full 14/14 and successful isolated encrypted restoration with prior and current image readbacks. No repeat is required for documentation changes. The prior image is UTC-only. Keep one graph worker per database.

The staging API recipe sets UV_NO_DEV=1 for locked sync. Only the disposable fixture explicitly installs the development group. The web builder installs development tools and prunes them before copying node_modules into the non-root runtime. The recipes do not intentionally install test groups in runtime images. No installed-package census or vulnerability scan of these removed images was performed. Verify final contents independently, including transitive tools, the retained uv binary and copied .next cache. Pin base images by digest and review image provenance and patching before promotion.

## Staging procedure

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

## Verify the timezone correction after the second run

Run in a Docker-authorized Windows PowerShell terminal from outputs. Keep the same version-matched browser test copy, including drill-evidence.ts and learner.ts. The runner checks source equality. The command below invokes exactly two scenarios first. On success run one full suite. Each invocation uses a new isolated Compose project and the same scoped cleanup. Neither uses live identity or AI credentials.

```powershell
$env:DRILL_WEB_TESTS = (Resolve-Path ../work/phase3m-final-web).Path
$env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path ../work/playwright-browsers).Path
$python = (Resolve-Path apps/api/.venv/Scripts/python.exe).Path
& $python infra/drill/run.py --check --focused
if ($LASTEXITCODE) { throw "Check failed" }
& $python infra/drill/run.py --run --focused
if ($LASTEXITCODE) { throw "Inspect the focused project diagnostics before proceeding" }
& $python infra/drill/run.py --run
if ($LASTEXITCODE) { throw "Inspect the full project diagnostics" }
```

Require 2 passes and then 14 passes. Record project, revision, image IDs, durations and exits. A cached older image is insufficient. API build must pass the ZoneInfo check with PYTHONTZPATH empty. Keep normal browser timezones. Never force UTC to hide an unavailable alias.

In addition to logs/drill/PROJECT_ID.json, browser failures write one small JSON per test under logs/drill/PROJECT_ID/. Inspect the assertion class, page category, status flags and at most 48 classified gateway events. Timing values are milliseconds. Status 0 indicates a failed request and null means no response was observed. Page state can be unavailable after a timeout. No raw URLs, private IDs, request or response bodies, cookies, screenshots or traces are copied into these reports. Do not upload temporary Playwright data. Check the actual results before any encrypted container restore or deployment rollback work.

Before Playwright, inspect the printed logs/drill/PROJECT_ID/zones.json path. For UTC, Asia/Kolkata and Asia/Calcutta, system_file reports file presence, runtime reports normal ZoneInfo resolution and package reports resolution with system lookup disabled in a separate interpreter. A false system_file with both other flags true is consistent with a working packaged fallback. Correlate these flags with any browser failure summaries. Do not infer the previous image configuration from the new build.
The owner verified both corrected runs on December 14 at cf69f8f. Use the separate recovery procedure for database and rollback work without rerunning the browser suite.
The [isolated recovery and rollback drill](DISASTER_RECOVERY_GUIDE.md#phase-4c-synthetic-docker-recovery-and-rollback) uses two pinned application revisions. Require its separate evidence before accepting container recovery. The earlier image is qualified only for UTC readback.

## Web runtime follow-up

The Windows locked production install retained @playwright/test, playwright and playwright-core even after pruning development and peer dependencies. Next lists an optional Playwright peer. The disposable builder now removes these three test directories, their CLI shims and build cache after compilation, and verifies the production dependency tree. Build tools remain in the build stage only. A separate filtered Windows copy passed npm ls --omit=dev --all and returned HTTP 200 with Sign in at loopback /auth/login. This tests package removal, not a Linux rebuild. Verify the candidate image, login and integration path on an authorized Docker host. The prior 14-case result and the two pinned recovery images remain historical evidence. Network, user, timezone handling and recovery recipes were unchanged.
