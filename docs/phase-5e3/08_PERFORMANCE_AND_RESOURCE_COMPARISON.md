# Matched workstation measurements

Fresh Windows processes in execution order. Preparation and peak are per process, repeated in both rows. Latencies in ms. QPS describes serial measured calls.

| Engine | Run | Pass | Prep | Calls | Median | p95 | Max | QPS | PeakBytes | Errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | 1 | first | 202.007000 | 120 | 5.882050 | 10.176600 | 13.805400 | 167.513424 | 71663616 | 0 |
| lexical | 1 | warm | 202.007000 | 600 | 5.251800 | 7.129000 | 10.170300 | 199.138236 | 71663616 | 0 |
| bm25 | 1 | first | 181.249900 | 120 | 6.681450 | 9.606000 | 12.586400 | 156.087104 | 71475200 | 0 |
| bm25 | 1 | warm | 181.249900 | 600 | 6.437300 | 9.109900 | 12.619100 | 161.255224 | 71475200 | 0 |
| bm25 | 2 | first | 174.517600 | 120 | 4.836400 | 9.028300 | 12.157500 | 199.407593 | 71430144 | 0 |
| bm25 | 2 | warm | 174.517600 | 600 | 5.972000 | 7.364000 | 12.679900 | 181.658801 | 71430144 | 0 |
| lexical | 2 | first | 172.477900 | 120 | 6.030100 | 8.583600 | 10.759800 | 170.520816 | 71565312 | 0 |
| lexical | 2 | warm | 172.477900 | 600 | 5.760850 | 11.510800 | 14.845100 | 163.747664 | 71565312 | 0 |

Each process prepared an isolated synthetic SQLite corpus, then measured one full pass and five warm passes in fixed order. First pass excludes interpreter startup. Authorization and per-query work including candidate frequency statistics are inside the retrieval boundary. There is no reusable BM25 index or external service. Windows process peak working set includes Python, libraries and fixtures. No process peaks are added together.

Mean warm p95 was 9.3199 ms lexical and 8.23695 ms BM25. The first pair alone exceeded the 1.25 ratio. The reversed pair favored BM25. Use the predeclared aggregate, with substantial host variability. Maximum peaks were 71,663,616 and 71,475,200 bytes respectively. These differences do not predict concurrent production capacity or guarantee a speedup.

[Raw observations](evidence/resources.json)
