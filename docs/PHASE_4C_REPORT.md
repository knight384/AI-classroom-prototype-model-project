# 4C · Infrastructure

On 2026-12-13 the static staging topology passed. Docker Desktop reported a missing Linux engine pipe. Image builds, container scanning, restart health, alert delivery and coordinated restore remain blocked. [Staging runbook](PRODUCTION_DEPLOYMENT_GUIDE.md) · [Recovery drill](DISASTER_RECOVERY_GUIDE.md)

PR #26 follow-up checked docker --context desktop-linux info once. Missing dockerDesktopLinuxEngine pipe persists. No Docker builds, restores or runtime acceptance. The separate [local recovery rehearsal](DISASTER_RECOVERY_GUIDE.md) passed on two engines. Encrypted off-host restore, persistent withdrawal ledger, operational RPO/RTO, prior application deployment rollback and container failover remain open.

## 2026-12-14 · PR #27 follow-up

The owner confirmed Docker Desktop 4.86.0, Linux AMD64 client/server 29.7.2, Compose 5.3.1, WSL 2 and hello-world on the host. Inside Codex the desktop-linux info probe returned permission denied on dockerDesktopLinuxEngine, exit 1. The prior missing-pipe diagnosis no longer applies. No containers, images, volumes or networks were created or changed by this session. No Docker build IDs, timing or container capacity results are available.

[Host procedure](PRODUCTION_DEPLOYMENT_GUIDE.md) prepared without changing staging. Both staging and disposable Compose topology checks passed, exit 0. The test-only monitor and fixture preparation passed 2 tests in 7.55 s, exit 0 with the API pytest configuration. The first 2-test run passed in 6.17 s with an unregistered marker warning when the API configuration was omitted. The idle probe used the real worker loop with SQLite and simulated admission loss. No live notifications were sent. [Encrypted archive and prior application checks](DISASTER_RECOVERY_GUIDE.md) passed locally.

Blocked until host execution are image builds, runtime initialization, synthetic container browser verification, single-worker observation, in-place reconnect, shutdown and container metrics. Container backup and prior image rollback require a further dedicated drill even after the runner passes. Do not count the local cold rehearsal as container, off-host or production acceptance. Preserve one graph worker per database and NO-GO.
