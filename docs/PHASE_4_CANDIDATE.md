# Phase 4 candidate verification

## Two owner runs at 6c7188f

[Sanitized extracts](evidence/phase4-candidates.json) preserve the original report hashes, exact current, prior and web IDs, stages and outcomes. Both runs passed AES-256-GCM integrity negatives, fresh transactional PostgreSQL restore, withdrawal reconciliation including missing receipt rejection, retained and withdrawn citations, owner boundaries, accepted score of three, queued work recovery, stale lease rejection and paused and completed rollback. Final target signals were 200/200/200. Transient queue 503 during recovery was permitted before worker progress. Both removed all nine resources. Neither command passed overall. These synthetic samples establish no production RTO or RPO.

| Attempt | Encrypted bytes | Dump + encryption s | Snapshot age s | Restore s | Through validation s | Cleanup s | API timeout s | Web ValueError s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 84595 | 0.959 | 30.747 | 1.302 | 44.740 | 18.483 | 819.180 | 556.159 |
| 2 | 84611 | 6.759 | 76.093 | 5.595 | 86.575 | 18.250 | 608.158 | 278.463 |

Both API inventories contain 69 packages. Both Linux web inventories contain 41. Starting from the Windows 40, remove @img/sharp-win32-x64 and @next/swc-win32-x64-msvc and add @img/sharp-libvips-linux-x64, @img/sharp-linux-x64 and @next/swc-linux-x64-gnu. No shared versions changed. Both rebuilds matched the runtime checks but had different IDs from the original deleted images. The original full inventory remains unknown.

## Decision

Use afb1fb2 for the rebuild. The application and staging tree matches merged b97643c, but the Git archive also identifies its revision. The controller requires the [original input digest and base references](evidence/phase4-hardened.json). It targets Linux amd64 and compares the user, non-root UID, runtime probes and package counts. A different ID means a different image. Build metadata including a per-run ownership label can change identity. Equal counts cannot prove equal inventories. Only the rebuild has full package lists. Compare the web delta against the [40 lock-matched manifests on Windows](evidence/phase4-native-web.json). Original Linux package names cannot be reconstructed from its count of 41.

The earlier cf69f8f to d5a5d4b rehearsal stands with the UTC-only qualification for d5a5d4b. For this rehearsal use cf69f8f for rollback because it shares schema 0023_mock_exam_attempts and includes the timezone correction. Validate retained and withdrawn tutor citations after restore and rollback. A failed compatibility check blocks acceptance. Keep the database closed to learners throughout.

## One isolated host operation

From the outputs root with Docker Desktop on Linux containers, existing project Python environment and Git history. Confirm the existing Docker ID has Scout access with no additional charge and that automatic repository analysis is disabled. Authorization covers one-off package metadata analysis only. Do not sign in, enable a repository, upload layers or buy access. If eligibility or data scope is uncertain, omit --authorized-scout. That runs the recovery and inventory checks alone.

~~~powershell
.\apps\api\.venv\Scripts\python.exe .\infra\drill\candidate.py --run --authorized-scout
$code = $LASTEXITCODE
Write-Output "Candidate exit $code"
~~~

Use the printed logs/drill/*-candidate.json from that invocation and its exit code. Never forward raw console logs, Docker configuration, database data or keys. The runner builds the current API once, uses the prior API for paused and completed readback and builds web once. No browser repetition. Recovery uses disposable private PostgreSQL clusters with sequential application processes and one graph worker per database. It checks AES-256-GCM context binding, separate decryption, alteration, truncation, wrong key and context, withdrawal reconciliation including a missing receipt, stale leases, pending work, scores and ownership. Cleanup is scoped to this project. Inspect cleanup even on failure.

Exit 1 indicates incomplete verification or cleanup failure. Exit 2 indicates findings requiring review when both scans returned usable results. Exit 0 applies only to requested checks. Require recovery_verified, both rollback flags, successful cleanup, both scan records and review of any differences before closeout. If scanning was omitted, only after eligibility confirmation use --scan-only --authorized-scout in place of --run to rebuild and scan without repeating restoration. No automatic retry. Never treat missing results as zero vulnerabilities.

## Scanner boundary

Local Docker Scout v1.24.0 supports [local image CVE analysis](https://docs.docker.com/reference/cli/docker/scout/cves/). Local selection prevents a registry pull for analysis. [One-off analysis](https://docs.docker.com/scout/explore/analysis/) still uses remote advisory matching. [Account access](https://docs.docker.com/scout/quickstart/) and [plan limits](https://docs.docker.com/scout/) must be checked on the host. The sandbox cannot open the Docker Desktop Linux engine named pipe. Account entitlement, service connectivity and feed freshness are unverified. Trivy and Grype were unavailable. A separately approved offline scanner with an independently dated database is an alternative.

Retain each scanner version, UTC check time, image ID, severity counts, package version, advisory and available solution versions. Counts are GitLab report rows. Review ambiguous solutions against the advisory before remediation. The [advisory service](https://docs.docker.com/scout/deep-dive/advisory-db-sources/) updates independently. A null feed date means no verified feed timestamp. Scan time cannot substitute for it. This scope excludes the fixture, historical rollback image and infrastructure images.

## Local controller evidence

On 15 December 2026 the candidate and hardened controller selection passed 19 tests in 15.93 seconds, exit 0. Ruff passed. The first recovery selection returned three passes and three failures in 353.70 seconds, exit 1, including initdb and separate-process timeouts and a subprocess error. A complete rerun passed five of six in 604.64 seconds, exit 1. Candidate health validation failed after recovery with HTTP 503 and a psycopg cancellation timeout. An overlapping fail-fast diagnostic stopped on historical initdb at the 90-second deadline, one failure in 131.21 seconds, exit 1.

With a shorter temporary root, the native PostgreSQL candidate and separate-process crypto tests both passed in 341.16 seconds, four deselected, exit 0. No deadlines changed. Neither the temporary path nor system load is a proven cause. No clean single full recovery run is claimed. The native snapshot and archived Python subprocess tests do not verify a container pg_dump restore or a Docker Scout analysis. Preserve readiness failures for investigation if repeated. The owner-run hardened integration remains the evidence for all 14 signed cases.
