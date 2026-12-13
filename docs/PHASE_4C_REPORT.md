# 4C · Infrastructure

On 2026-12-13 the static staging topology passed. Docker Desktop reported a missing Linux engine pipe. Image builds, container scanning, restart health, alert delivery and coordinated restore remain blocked. [Staging runbook](PRODUCTION_DEPLOYMENT_GUIDE.md) · [Recovery drill](DISASTER_RECOVERY_GUIDE.md)

PR #26 follow-up checked docker --context desktop-linux info once. Missing dockerDesktopLinuxEngine pipe persists. No Docker builds, restores or runtime acceptance. The separate [local recovery rehearsal](DISASTER_RECOVERY_GUIDE.md) passed on two engines. Encrypted off-host restore, persistent withdrawal ledger, operational RPO/RTO, prior application deployment rollback and container failover remain open.
