# Local measurement protocol

Proposed baseline is one synthetic learner on Windows with loopback services and a single graph worker. Require zero lost submissions, zero cross-owner access and successful recovery before increasing load. Agree numerical service targets and resource budgets before scaling to 10, 50 or 100 simulated learners. Run separate cold and warm passes, timestamp admission, claim and completion, and sample host CPU, working set, database waits and storage growth. Record failures separately and calculate percentiles only on adequate samples.

Historical trace measurements cover 77 and 80 requests in two failed scenarios. These samples are biased toward delays. They cannot establish sustainable capacity. [Measured timings](PHASE_3M_REPORT.md)

On December 13, Windows Python 3.12.14, single process with backend tests running separately, 1,000 samples per operation. FSRS 6.3.4 new-card Good median 25.9 µs, p95 34.4 µs, p99 71.597 µs. Four-question snapshot median 501.3 µs, p95 697.37 µs, p99 1146.865 µs. Run python -m experiments.phase4_latency in apps/api. These in-memory measurements exclude database and network time. [Raw summary](evidence/latency.json)

## First disposable Docker run · 2026-12-14

Owner measurements at 67189ab on Windows Docker Desktop Linux AMD64. Build times were API 34.007 s, web 112.78 s and fixture 7.351 s. Single memory samples were API 158.7 MiB, PostgreSQL 40.19 MiB, web 64.25 MiB and worker 161.9 MiB. Other projects were running and interference was not quantified. No image hashes, cache attribution, latency percentiles, workload capacity or cost estimates can be inferred. Browser connection refusal ended the run with exit 1. [First run details](PHASE_4C_REPORT.md)
