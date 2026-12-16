# Phase 4 candidate verification

## Owner decision of 16 December 2026

The procedures below are preserved for future reference. Do not run them during transition. Reassess the scope and candidate pins after 5I.

[Deferred verification register](DEFERRED_VERIFICATION_REGISTER.md) governs DV01–DV14 after Phase 5. Production and pilot remain **NO-GO**. Continue dependency checks, security regressions and serious vulnerability remediation throughout. One graph worker per database.

## Earlier record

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

## Remaining host operation

From the outputs root with Docker Desktop Linux containers, the existing Python environment and the same signed-in no-extra-charge Scout entitlement. Do not sign in, enroll a repository, purchase access, upload image layers or enable automatic analysis. Stop if the entitlement or data scope changed.

~~~powershell
.\apps\api\.venv\Scripts\python.exe .\infra\drill\candidate.py --scan-only --authorized-scout
~~~

Return the printed logs/drill/*-scan.json and process exit only. Never send raw scanner output or configuration. The controller verifies CLI capabilities, report parsing and archive hash, builds and probes only current production API and web, then requests one local analysis per inspected ID. No database, backup, rollback, fixture, browser, automatic retry or prior image. The combined invocation is rejected. Recovery status must read not_run. Check cleanup_ok and both tag removals.

Exit 0 requires complete reports without findings and successful cleanup. Exit 2 means at least one report contains findings and both are usable. Exit 1 means an incomplete operation or cleanup failure. Findings still require review if the other scan fails. No further automatic scan is authorized.

## Investigation at 6c7188f

The API stages exceeded the nominal subprocess budget. The recorded stage wraps version discovery, CVE analysis and process teardown. The historical evidence cannot locate the stall. A Windows plugin descendant holding an inherited pipe could delay timeout cleanup, but there is no process trace to confirm that. The new invocation keeps the 600-second CVE deadline, uses temporary file handles instead of captured pipes for that command and disables interactive stdin. The deadline bounds the direct process, not all descendant activity or total wall time.

The two web ValueErrors were Python-side exceptions. A CLI failure ordinarily raises CalledProcessError. The old adapter also accepted exit 2 and parsed stdout. Among possible ValueError sites are version recognition, report status, exit mismatch, severity and package validation. The earlier JSON contains neither the failing line nor the original exit and payload. A particular parser defect or service failure cannot be established retrospectively.

Installed v1.24.0 help and the [Docker CLI reference](https://docs.docker.com/reference/cli/docker/scout/cves/) support local://, GitLab JSON, --output and --exit-code with 2 for findings. SARIF, SPDX and SBOM are distinct formats. The adapter consumes a subset of the [GitLab container report structure](https://docs.gitlab.com/development/integrations/secure/), not a complete schema validator. No real Scout payload was available for schema verification. It reads only the designated temporary report up to 32 MiB. It checks vulnerability rows, dependency package and version, identifiers or row ID, severity, solution hints and exit consistency. An empty collection needs explicit analysis success. Unsupported variants fail closed.

Sanitized diagnostic fields distinguish process exit, timeout, missing or invalid JSON, unsupported schema, parser errors, findings and cleanup. Only byte counts and allowlisted signal names from the last 16 KiB of stdout and stderr are retained. Authentication, connectivity, access, service limits, image lookup and argument signals are hints. They cannot identify a specific endpoint or prove an outage. Incomplete scans have no severity totals. If blocked, preserve the JSON and request separate authorization before any offline alternative or additional attempt.

## Scanner boundary

Local Docker Scout v1.24.0 supports [local image CVE analysis](https://docs.docker.com/reference/cli/docker/scout/cves/). Local selection prevents a registry pull for analysis. [One-off analysis](https://docs.docker.com/scout/explore/analysis/) still uses remote advisory matching. [Account access](https://docs.docker.com/scout/quickstart/) and [plan limits](https://docs.docker.com/scout/) must be checked on the host. The sandbox cannot open the Docker Desktop Linux engine named pipe. Account entitlement, service connectivity and feed freshness are unverified. Trivy and Grype were unavailable. A separately approved offline scanner with an independently dated database is an alternative.

Retain each scanner version, UTC check time, image ID, severity counts, package version, advisory and available solution versions. Counts are GitLab report rows. Review ambiguous solutions against the advisory before remediation. The [advisory service](https://docs.docker.com/scout/deep-dive/advisory-db-sources/) updates independently. A null feed date means no verified feed timestamp. Scan time cannot substitute for it. This scope excludes the fixture, historical rollback image and infrastructure images.

## Local controller evidence

On 15 December 2026 the candidate and hardened controller selection passed 19 tests in 15.93 seconds, exit 0. Ruff passed. The first recovery selection returned three passes and three failures in 353.70 seconds, exit 1, including initdb and separate-process timeouts and a subprocess error. A complete rerun passed five of six in 604.64 seconds, exit 1. Candidate health validation failed after recovery with HTTP 503 and a psycopg cancellation timeout. An overlapping fail-fast diagnostic stopped on historical initdb at the 90-second deadline, one failure in 131.21 seconds, exit 1.

With a shorter temporary root, the native PostgreSQL candidate and separate-process crypto tests both passed in 341.16 seconds, four deselected, exit 0. No deadlines changed. Neither the temporary path nor system load is a proven cause. No clean single full recovery run is claimed. The native snapshot and archived Python subprocess tests do not verify a container pg_dump restore or a Docker Scout analysis. Preserve readiness failures for investigation if repeated. The owner-run hardened integration remains the evidence for all 14 signed cases.
