# Development selection

Each row uses only the development half. The first column gives k1/b for each candidate. Quality is measured at three, latency in milliseconds. The final column divides warm p95 by the control value.

| Engine | P | R | MRR | Hit | DCG | nDCG | MAP | MicroRecall | Complete | Abstain | Deny | p95 | Ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lexical | 0.379630 | 0.861111 | 0.810185 | 0.888889 | 6.376608 | 0.782089 | 0.777778 | 0.854167 | 30 | 0.166667 | 1.000000 | 7.772800 | 1.000000 |
| 1.2/0.75 | 0.416667 | 0.944444 | 0.819444 | 0.944444 | 6.678184 | 0.820506 | 0.805556 | 0.937500 | 34 | 0.166667 | 1.000000 | 7.614700 | 0.979660 |
| 0.8/0.75 | 0.416667 | 0.944444 | 0.819444 | 0.944444 | 6.703642 | 0.822736 | 0.810185 | 0.937500 | 34 | 0.166667 | 1.000000 | 7.308500 | 0.940266 |
| 1.6/0.75 | 0.416667 | 0.944444 | 0.805556 | 0.944444 | 6.606420 | 0.814220 | 0.798611 | 0.937500 | 34 | 0.166667 | 1.000000 | 7.264500 | 0.934605 |
| 1.2/0.0 | 0.398148 | 0.916667 | 0.828704 | 0.944444 | 6.555503 | 0.807485 | 0.800926 | 0.895833 | 32 | 0.166667 | 1.000000 | 7.409300 | 0.953234 |

All four passed the development safety filter. The reference and 0.8/0.75 tied on recall and reciprocal rank. Higher normalized discounted gain selected **0.8/0.75**. The zero-normalization control tests whether short passages benefit from normalization. Latency did not break ties. No further parameter search.

[Development results](evidence/development.json) · [Measurements](evidence/development-times.json) · [Frozen decision](evidence/freeze.json)
