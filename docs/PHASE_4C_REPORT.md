# 4C · Infrastructure

On 2026-12-13 the static staging topology passed. Docker Desktop reported a missing Linux engine pipe. Image builds, container scanning, restart health, alert delivery and coordinated restore remain blocked. [Staging runbook](PRODUCTION_DEPLOYMENT_GUIDE.md) · [Recovery drill](DISASTER_RECOVERY_GUIDE.md)

PR #26 follow-up checked docker --context desktop-linux info once. Missing dockerDesktopLinuxEngine pipe persists. No Docker builds, restores or runtime acceptance. The separate [local recovery rehearsal](DISASTER_RECOVERY_GUIDE.md) passed on two engines. Encrypted off-host restore, persistent withdrawal ledger, operational RPO/RTO, prior application deployment rollback and container failover remain open.

## 2026-12-14 · PR #27 follow-up before host execution

The owner confirmed Docker Desktop 4.86.0, Linux AMD64 client/server 29.7.2, Compose 5.3.1, WSL 2 and hello-world on the host. Inside Codex the desktop-linux info probe returned permission denied on dockerDesktopLinuxEngine, exit 1. The prior missing-pipe diagnosis no longer applies. No containers, images, volumes or networks were created or changed by this session. No Docker build IDs, timing or container capacity results are available.

[Host procedure](PRODUCTION_DEPLOYMENT_GUIDE.md) prepared without changing staging. Both staging and disposable Compose topology checks passed, exit 0. The test-only monitor and fixture preparation passed 2 tests in 7.55 s, exit 0 with the API pytest configuration. The first 2-test run passed in 6.17 s with an unregistered marker warning when the API configuration was omitted. The idle probe used the real worker loop with SQLite and simulated admission loss. No live notifications were sent. [Encrypted archive and prior application checks](DISASTER_RECOVERY_GUIDE.md) passed locally.

Blocked until host execution are image builds, runtime initialization, synthetic container browser verification, single-worker observation, in-place reconnect, shutdown and container metrics. Container backup and prior image rollback require a further dedicated drill even after the runner passes. Do not count the local cold rehearsal as container, off-host or production acceptance. Preserve one graph worker per database and NO-GO.

### Native regression evidence

The application and web sources remain unchanged from d5a5d4b. Opt-in drill modules are verified separately. Windows Python 3.12 locked environment, fresh disposable PostgreSQL and SQLite, python -m pytest -q --tb=short passed 264 in 349.99 s, exit 0. Native Playwright with one worker and matching staged frontend passed 24 standalone in 1.3 min and 14 signed integrated in 2.1 min, both exit 0. Each completed suite had zero failures and skips. A relative path launcher error prevented the first integration invocation after a directory change. The successful independent invocation used an absolute script path. Local logs under the sibling work directory are p4c-full.log, p4c-standalone.log and p4c-integrated2.log. No container scenarios executed. Ruff lint and format passed for the API and drill. The unchanged frontend was not rebuilt locally.

## First owner Docker Desktop run and correction

Owner-supplied results at 67189ab for classdr00e3efd7171b4280ba87ca5fc3362373. Configuration exit 0, actual run exit 1. No separate full transcript was available for this review. [Build and resource measurements](PERFORMANCE_BENCHMARK_REPORT.md). API and fixture ran as classroom, web as node. PostgreSQL 18.7 initialized. Both migrations and checkpoint initialization exited 0 at revision 0023_mock_exam_attempts. API, DB, worker and web became healthy. All three initial probes returned 200. Stopping the worker emitted the local alert. During the database outage live stayed 200 and ready and queue returned 503. All three recovered to 200. API restart and worker recovery passed.

CSV parsing passed. The 13 browser-dependent scenarios failed with net::ERR_CONNECTION_REFUSED at 127.0.0.1:52317. The web status showed only 3000/tcp. The owner confirmed cleanup of six containers, one volume, one network and three application image tags. The original container inspection is unavailable.

Re-rendering the old Compose file with DR_PORT=52317 confirmed an explicit TCP mapping from 127.0.0.1:52317 to 3000. No second override was loaded. The web process listened on all container interfaces, its health check ran inside the container, and the runner supplied the same port to Playwright and AUTH_APP_ORIGIN. The failure occurred before browser authentication. Missing effective publication on the internal-only network is a plausible explanation. The precise Docker Desktop forwarding cause remains unconfirmed.

At 7383b46 the original services stay internal. A dedicated fixed-destination TCP forwarder joins a separate project bridge with gateway priority 1. No API or database publication. Docker inspection and bounded HTTP checks now gate the browser run. [Operator procedure](PRODUCTION_DEPLOYMENT_GUIDE.md).

From apps/api with PYTHONPATH set to .;tests;../../infra/drill, python -m pytest -c pyproject.toml -q ../../infra/drill --tb=short passed 13, zero failures or skips in 40.46 s, exit 0. This count includes the earlier two fixture tests. Missing, duplicate, wrong and wildcard mappings, changed service topology, HTTP redirects, refusal, errors, login and sanitized evidence were covered. Both topology checks, Ruff lint/format and node --check passed. A native host smoke test with temporary loopback addresses passed both real Next.js pages through the relay at port 58265. No Docker runtime access here. No corrected container integration result yet.
