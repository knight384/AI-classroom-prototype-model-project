# Workstation retrieval performance

[Primary measurements](evidence/performance.json) · Windows 11 AMD64, Python 3.12.14, one async caller, in-memory SQLite. 48 source records, 36 inserted documents, 132 inserted pages, 120 queries per pass. No persistent index. Timed preparation covers manifest loading, validation and database setup, excluding interpreter import. Actual retrieval includes validation, selected document read, lexical search where allowed, ID translation, digest and response construction. No scoring, reports or injected faults in per-call times.

First full pass follows setup without warmup. It is a first pass on a shared engine, not a cleared OS cache before each query. Then isolation checks and five same-order warm passes. Median, nearest-rank p95 and max are milliseconds. QPS divides calls by summed timed intervals and includes expected denials.

| Pass | Calls | Median | p95 | Max | QPS | Errors |
|---|---:|---:|---:|---:|---:|---:|
| Primary first | 120 | 6.819 | 15.209 | 92.170 | 117.90 | 0 |
| Primary warm | 600 | 7.274 | 10.816 | 78.374 | 138.28 | 0 |
| Repeat first | 120 | 7.068 | 8.798 | 12.035 | 149.92 | 0 |
| Repeat warm | 600 | 6.987 | 8.860 | 28.711 | 148.85 | 0 |

Preparation measured 177.981ms and 218.062ms. The primary warm tail improved while median increased. Retain both runs rather than choosing the faster one. Separate Windows GetProcessMemoryInfo reading inside the Python process yielded 70,565,888 bytes peak working set (67.30 MiB) after the complete benchmark. The launcher-only 4,476,928-byte reading was excluded. The in-process run took 12.494s excluding imports and overlapped regression work. This is whole-process footprint, not incremental ranker memory. Compare challengers in new matched runs. No production throughput, network, ingestion or concurrent load claim. DV10 remains open.
