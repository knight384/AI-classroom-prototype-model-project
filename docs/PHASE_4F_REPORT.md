# 4F · Capacity

One graph worker per database is mandatory. Retain per-owner limits and bounded retries. No measured enrollment ceiling is approved. [Benchmark protocol](PERFORMANCE_BENCHMARK_REPORT.md) · [Cost model](OPERATING_COST_REPORT.md)

## Bounded local workload protocol v1

Start with one synthetic owner and then ten concurrent readers. Run ten rounds per tier against isolated SQLite, measure application readiness and owned library queries, then time ten persisted exam submissions, 100 scheduled reviews and one ten-document backlog with one abandoned claim. Require successful operations, correct scores, newer claim generation and exact document readback before reporting timings. Stop at ten for this workstation. No latency, concurrency or cost threshold has owner approval. Record failed attempts separately. Do not contact live services.
The first complete observation exited 0. See the performance report for distributions and workload limits. Higher tiers, network and database telemetry, independent cost ceilings, sustained load and production headroom remain unverified.
