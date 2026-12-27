# Frozen comparison

Evaluation alone decides the quality gates. Combined scores include the selection data. Complete counts questions with all groups present. Micro recall pools required groups, while macro recall weights each answerable question equally. Metrics are rounded only for display.

| Set | Engine | K | P | R | MRR | Hit | DCG | nDCG | MAP | MicroRecall | Complete |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| evaluation | Lexical | 1 | 0.722222 | 0.583333 | 0.722222 | 0.722222 | 4.833333 | 0.690476 | 0.722222 | 0.541667 | 16 |
| evaluation | Lexical | 3 | 0.370370 | 0.819444 | 0.773148 | 0.833333 | 6.272454 | 0.766107 | 0.743056 | 0.833333 | 29 |
| evaluation | Lexical | 6 | 0.208333 | 0.930556 | 0.797222 | 0.944444 | 6.620313 | 0.812604 | 0.771759 | 0.937500 | 33 |
| evaluation | BM25 | 1 | 0.638889 | 0.513889 | 0.638889 | 0.638889 | 4.361111 | 0.623016 | 0.638889 | 0.479167 | 14 |
| evaluation | BM25 | 3 | 0.388889 | 0.875000 | 0.754630 | 0.888889 | 6.247971 | 0.768726 | 0.731481 | 0.875000 | 31 |
| evaluation | BM25 | 6 | 0.208333 | 0.930556 | 0.766204 | 0.944444 | 6.445140 | 0.791362 | 0.747685 | 0.937500 | 33 |
| development | Lexical | 1 | 0.750000 | 0.597222 | 0.750000 | 0.750000 | 4.805556 | 0.686508 | 0.750000 | 0.562500 | 16 |
| development | Lexical | 3 | 0.379630 | 0.861111 | 0.810185 | 0.888889 | 6.376608 | 0.782089 | 0.777778 | 0.854167 | 30 |
| development | Lexical | 6 | 0.217593 | 0.986111 | 0.835648 | 1.000000 | 6.816730 | 0.838780 | 0.813657 | 0.979167 | 35 |
| development | BM25 | 1 | 0.722222 | 0.569444 | 0.722222 | 0.722222 | 4.500000 | 0.642857 | 0.722222 | 0.541667 | 15 |
| development | BM25 | 3 | 0.416667 | 0.944444 | 0.819444 | 0.944444 | 6.703642 | 0.822736 | 0.810185 | 0.937500 | 34 |
| development | BM25 | 6 | 0.217593 | 0.972222 | 0.826389 | 0.972222 | 6.814753 | 0.835230 | 0.819213 | 0.979167 | 35 |
| overall | Lexical | 1 | 0.736111 | 0.590278 | 0.736111 | 0.736111 | 4.819444 | 0.688492 | 0.736111 | 0.552083 | 32 |
| overall | Lexical | 3 | 0.375000 | 0.840278 | 0.791667 | 0.861111 | 6.324531 | 0.774098 | 0.760417 | 0.843750 | 59 |
| overall | Lexical | 6 | 0.212963 | 0.958333 | 0.816435 | 0.972222 | 6.718522 | 0.825692 | 0.792708 | 0.958333 | 68 |
| overall | BM25 | 1 | 0.680556 | 0.541667 | 0.680556 | 0.680556 | 4.430556 | 0.632937 | 0.680556 | 0.510417 | 29 |
| overall | BM25 | 3 | 0.402778 | 0.909722 | 0.787037 | 0.916667 | 6.475806 | 0.795731 | 0.770833 | 0.906250 | 65 |
| overall | BM25 | 6 | 0.212963 | 0.951389 | 0.796296 | 0.958333 | 6.629947 | 0.813296 | 0.783449 | 0.958333 | 68 |

At three, complete held-out support rose from 29 to 31 of 36. Recall gained 5.56 percentage points. MRR lost 1.85 points and MAP also declined. The small nDCG improvement cannot compensate under the fixed rule. At six both methods have the same macro recall. Better ordering at one cutoff does not recover every missing evidence group. This small synthetic benchmark does not measure answer accuracy or classroom effectiveness.

[Per-query ranks, diagnostics and full precision metrics](evidence/quality.json)
