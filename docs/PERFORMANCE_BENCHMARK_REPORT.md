# Local measurement protocol

## Candidate evidence after 6c7188f

Both [owner reports](evidence/phase4-candidates.json) confirm encrypted restore, paused and completed application rollback, and nine scoped removals each. Both overall commands exited 1 because Scout remained incomplete. Use only the [scan-only procedure](PHASE_4_CANDIDATE.md). The intermittent native failures remain unexplained. Production and pilot remain NO-GO.

## Hardened host observations

Owner-reported single run afb1fb2. Memory samples in MiB were API fixture 160.4, worker fixture 169.1, web 64.94, PostgreSQL 38.14 and ingress 10.4, totaling 442.98. Nine succeeded jobs averaged 0.464805 s elapsed. API build 80.017 s, fixture 9.780 s, Compose startup 48.300 s and cleanup 46.478 s.

Web BuildKit reported 62.2 s. The controller reported 977.499 s, a 915.299 s difference. In infra/drill/run.py execute samples perf_counter immediately before subprocess.run through process return. This includes Docker CLI start, build input and output handling, waiting and process exit. Image inspection is separate. BuildKit progress covers its own reported build interval. No synchronized trace, substage timings or raw console timeline establish where the difference occurred. Preserve both observations and do not infer a stall cause, capacity or SLA.


## Recovery measurements

On 14 December the owner reported 2/2 focused and 14/14 full Docker passes. The [separate recovery run](PHASE_4C_REPORT.md) passed with an 84,208-byte encrypted archive. Times are seconds from a single synthetic run.

| Stage | Seconds |
|---|---:|
| Current / prior builds | 13.529 / 6.387 |
| Consistent dump and encryption | 0.407 |
| Four authentication rejection checks | 0.700 |
| Source withdrawal / fresh target | 10.830 / 3.714 |
| Decryption and transactional restore | 0.684 |
| Withdrawal reconciliation | 11.253 |
| Candidate recovery | 12.542 |
| Prior completed / candidate completed | 11.576 / 14.122 |
| Scoped cleanup | 3.981 |

Snapshot age of 15.656 s spans the monotonic sample just before the dump stage to the sample after fresh target provisioning, including negative checks and withdrawal. It does not measure data loss. The 24.483 s through validation starts at that second sample and ends after candidate recovery, including restore, reconciliation, process startup, stats collection and report overhead. It excludes provisioning, both completed readbacks and cleanup. Probe maximum RSS ranged from 169,164 to 178,012 KiB. Database samples ranged from 39.78 to 46.52 MiB. No production RPO, RTO or capacity acceptance follows.

## Measurement plan

Proposed baseline is one synthetic learner on Windows with loopback services and a single graph worker. Require zero lost submissions, zero cross-owner access and successful recovery before increasing load. Agree numerical service targets and resource budgets before scaling to 10, 50 or 100 simulated learners. Run separate cold and warm passes, timestamp admission, claim and completion, and sample host CPU, working set, database waits and storage growth. Record failures separately and calculate percentiles only on adequate samples.

Historical trace measurements cover 77 and 80 requests in two failed scenarios. These samples are biased toward delays. They cannot establish sustainable capacity. [Measured timings](PHASE_3M_REPORT.md)

On December 13, Windows Python 3.12.14, single process with backend tests running separately, 1,000 samples per operation. FSRS 6.3.4 new-card Good median 25.9 µs, p95 34.4 µs, p99 71.597 µs. Four-question snapshot median 501.3 µs, p95 697.37 µs, p99 1146.865 µs. Run python -m experiments.phase4_latency in apps/api. These in-memory measurements exclude database and network time. [Raw summary](evidence/latency.json)

## First disposable Docker run · 2026-12-14

Owner measurements at 67189ab on Windows Docker Desktop Linux AMD64. Build times were API 34.007 s, web 112.78 s and fixture 7.351 s. Single memory samples were API 158.7 MiB, PostgreSQL 40.19 MiB, web 64.25 MiB and worker 161.9 MiB. Other projects were running and interference was not quantified. No image hashes, cache attribution, latency percentiles, workload capacity or cost estimates can be inferred. Browser connection refusal ended the run with exit 1. [First run details](PHASE_4C_REPORT.md)

## Second owner Docker run · 470f2d8

Reported builds in seconds were API 16.103, web 19.280 and fixture 4.476, totaling 39.859. Compose startup command took 59.532 s. Memory samples in MiB were API 160.2, PostgreSQL 38.2, web 67.22, worker 162 and ingress 10.41, totaling 438.03. Single samples with unknown cache and contention. Browser suite took 5.3 minutes including two failures (exit 1). No sustainable capacity or latency threshold follows from these measurements. [Investigation](PHASE_4C_REPORT.md)

## Corrected owner runs · December 14, 2026

Focused API/web/fixture builds took 8.207/10.337/3.121 s and Compose startup took 45.95 s. Full builds took 6.735/7.528/3.339 s (17.602 s combined), startup 34.538 s, Playwright 131.429 s and cleanup 44.187 s. Full-run memory samples were API 159.5, PostgreSQL 40.42, ingress 10.41, web 65.12 and worker 161.5 MiB (436.95 combined). Nine successful jobs averaged 0.380276 s elapsed. Single synthetic observations do not establish peak usage, capacity, live latency or cost acceptance.
The recovery measurements above supersede the earlier pending status. The isolated runner reports dump plus encryption, age at restore start, decrypt plus restore, time through validation, per-process maximum RSS in KiB, sampled database memory and scoped cleanup time. Do not substitute native pytest durations for these measurements.

## Phase 4F bounded benchmark v1

Run `python -m experiments.local_load` from apps/api in the locked environment. No supplied database is used. [Sanitized observation](evidence/phase4-local-load.json) was taken during native regression work on Windows Python 3.12.14. CPU contention was uncontrolled. A fresh database was migrated before timing. Wall time includes account seeding and in-process ASGI lifespan. It excludes migration and deletion. No network, model latency or billing was measured.

| Operation | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| Readiness, one then ten readers | 10 / 100 | 6.300 / 96.320 | - / 200.539 | - / 217.272 |
| Empty owner library, one then ten | 10 / 100 | 2.835 / 23.714 | - / 49.735 | - / 65.302 |
| Persist three-answer exam submission | 10 | 22.249 | - | - |
| New-card Good scheduling | 100 | 0.018 | 0.098 | 0.108 |
| Age from creation to successful worker claim | 10 | 438.307 | - | - |
| Text processing through worker return | 10 | 36.583 | - | - |

Nearest rank with p95 for at least 20 samples and p99 for at least 100. Ten rounds per tier include the first cold request. Empty-library results include repository and connection overhead. Exam timing excludes start. Card timing excludes storage. Ten 840-byte documents queued before draining. The first worker abandoned a zero-duration lease, released admission and a replacement reclaimed with a higher generation. One document worker at a time, zero graph work. Page readbacks and claims are included in drain throughput of 17.691 documents/s.

All timed operations completed without error (0% observed, fail-fast run exits without a success report on error). 3.867 s wall, 3.438 s process CPU, 168948 KiB peak process working set and 532480 SQLite bytes. Ten concurrent reads increased median readiness latency over fifteenfold. Profile database waits and query plans on isolated staging before considering indexes. No peak capacity, cost, hard restart or pilot limit can be inferred.
