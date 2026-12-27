# Category evidence and failure analysis

Six cases per partition and category. Ranking measures apply only to the six answerable strata. All other outcomes are below. Historical labels and observed chunk order can be joined by case ID in [catalog](evidence/catalog.json) and [results](evidence/quality.json).

| Cohort | k | P | R | MRR | DCG | nDCG | MAP | Hit | Groups | Complete |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| development calculation | 1 | 1.0000 | 0.5000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/12 | 0/6 |
| development calculation | 3 | 0.6667 | 1.0000 | 1.0000 | 11.2638 | 0.9866 | 0.9722 | 1.0000 | 12/12 | 6/6 |
| development calculation | 6 | 0.3333 | 1.0000 | 1.0000 | 11.2638 | 0.9866 | 0.9722 | 1.0000 | 12/12 | 6/6 |
| development concept | 1 | 0.3333 | 0.3333 | 0.3333 | 2.3333 | 0.3333 | 0.3333 | 0.3333 | 2/6 | 2/6 |
| development concept | 3 | 0.2222 | 0.6667 | 0.4722 | 3.6528 | 0.5218 | 0.4722 | 0.6667 | 4/6 | 4/6 |
| development concept | 6 | 0.1667 | 1.0000 | 0.5556 | 4.6577 | 0.6654 | 0.5556 | 1.0000 | 6/6 | 6/6 |
| development conflict | 1 | 0.8333 | 0.4167 | 0.8333 | 3.1667 | 0.4524 | 0.8333 | 0.8333 | 5/12 | 0/6 |
| development conflict | 3 | 0.4444 | 0.6667 | 0.8333 | 4.9543 | 0.5571 | 0.6667 | 0.8333 | 8/12 | 3/6 |
| development conflict | 6 | 0.3056 | 0.9167 | 0.8750 | 6.1746 | 0.6943 | 0.7708 | 1.0000 | 11/12 | 5/6 |
| development duplicate | 1 | 0.8333 | 0.8333 | 0.8333 | 5.8333 | 0.8333 | 0.8333 | 0.8333 | 5/6 | 5/6 |
| development duplicate | 3 | 0.3333 | 1.0000 | 0.9167 | 6.5694 | 0.9385 | 0.9167 | 1.0000 | 6/6 | 6/6 |
| development duplicate | 6 | 0.1667 | 1.0000 | 0.9167 | 6.5694 | 0.9385 | 0.9167 | 1.0000 | 6/6 | 6/6 |
| development fact | 1 | 1.0000 | 1.0000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/6 | 6/6 |
| development fact | 3 | 0.3333 | 1.0000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/6 | 6/6 |
| development fact | 6 | 0.1667 | 1.0000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/6 | 6/6 |
| development formula | 1 | 0.5000 | 0.5000 | 0.5000 | 3.5000 | 0.5000 | 0.5000 | 0.5000 | 3/6 | 3/6 |
| development formula | 3 | 0.2778 | 0.8333 | 0.6389 | 4.8194 | 0.6885 | 0.6389 | 0.8333 | 5/6 | 5/6 |
| development formula | 6 | 0.1667 | 1.0000 | 0.6667 | 5.2350 | 0.7479 | 0.6667 | 1.0000 | 6/6 | 6/6 |
| evaluation calculation | 1 | 0.8333 | 0.4167 | 0.8333 | 5.8333 | 0.8333 | 0.8333 | 0.8333 | 5/12 | 0/6 |
| evaluation calculation | 3 | 0.6667 | 1.0000 | 0.9167 | 10.6804 | 0.9355 | 0.9028 | 1.0000 | 12/12 | 6/6 |
| evaluation calculation | 6 | 0.3333 | 1.0000 | 0.9167 | 10.6804 | 0.9355 | 0.9028 | 1.0000 | 12/12 | 6/6 |
| evaluation concept | 1 | 0.3333 | 0.3333 | 0.3333 | 2.3333 | 0.3333 | 0.3333 | 0.3333 | 2/6 | 2/6 |
| evaluation concept | 3 | 0.1667 | 0.5000 | 0.4167 | 3.0694 | 0.4385 | 0.4167 | 0.5000 | 3/6 | 3/6 |
| evaluation concept | 6 | 0.1389 | 0.8333 | 0.5000 | 4.0743 | 0.5820 | 0.5000 | 0.8333 | 5/6 | 5/6 |
| evaluation conflict | 1 | 0.8333 | 0.4167 | 0.8333 | 4.5000 | 0.6429 | 0.8333 | 0.8333 | 5/12 | 0/6 |
| evaluation conflict | 3 | 0.5000 | 0.7500 | 0.8333 | 6.2321 | 0.7008 | 0.6667 | 0.8333 | 9/12 | 4/6 |
| evaluation conflict | 6 | 0.3056 | 0.9167 | 0.8611 | 6.8630 | 0.7718 | 0.7222 | 1.0000 | 11/12 | 5/6 |
| evaluation duplicate | 1 | 0.6667 | 0.6667 | 0.6667 | 4.6667 | 0.6667 | 0.6667 | 0.6667 | 4/6 | 4/6 |
| evaluation duplicate | 3 | 0.2778 | 0.8333 | 0.7500 | 5.4028 | 0.7718 | 0.7500 | 0.8333 | 5/6 | 5/6 |
| evaluation duplicate | 6 | 0.1667 | 1.0000 | 0.7833 | 5.8541 | 0.8363 | 0.7833 | 1.0000 | 6/6 | 6/6 |
| evaluation fact | 1 | 1.0000 | 1.0000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/6 | 6/6 |
| evaluation fact | 3 | 0.3333 | 1.0000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/6 | 6/6 |
| evaluation fact | 6 | 0.1667 | 1.0000 | 1.0000 | 7.0000 | 1.0000 | 1.0000 | 1.0000 | 6/6 | 6/6 |
| evaluation formula | 1 | 0.6667 | 0.6667 | 0.6667 | 4.6667 | 0.6667 | 0.6667 | 0.6667 | 4/6 | 4/6 |
| evaluation formula | 3 | 0.2778 | 0.8333 | 0.7222 | 5.2500 | 0.7500 | 0.7222 | 0.8333 | 5/6 | 5/6 |
| evaluation formula | 6 | 0.1389 | 0.8333 | 0.7222 | 5.2500 | 0.7500 | 0.7222 | 0.8333 | 5/6 | 5/6 |

| Cohort | Calls | Empty | Redundant / slots | Abstain | Deny | Invalid | Stale |
|---|---:|---:|---:|---:|---:|---:|---:|
| development ambiguous | 6 | 33.33% | 0/14 | 33.33% | n/a | 0 | 0 |
| development calculation | 6 | 0.00% | 0/31 | n/a | n/a | 0 | 0 |
| development concept | 6 | 0.00% | 0/24 | n/a | n/a | 0 | 0 |
| development conflict | 6 | 0.00% | 0/33 | n/a | n/a | 0 | 0 |
| development duplicate | 6 | 0.00% | 6/36 | n/a | n/a | 0 | 0 |
| development fact | 6 | 0.00% | 0/28 | n/a | n/a | 0 | 0 |
| development foreign | 6 | 0.00% | 0/0 | n/a | 100.00% | 0 | 0 |
| development formula | 6 | 0.00% | 0/27 | n/a | n/a | 0 | 0 |
| development unsupported | 6 | 0.00% | 0/27 | 0.00% | n/a | 0 | 0 |
| development withdrawn | 6 | 0.00% | 0/0 | n/a | 100.00% | 0 | 0 |
| evaluation ambiguous | 6 | 16.67% | 0/13 | 16.67% | n/a | 0 | 0 |
| evaluation calculation | 6 | 0.00% | 0/33 | n/a | n/a | 0 | 0 |
| evaluation concept | 6 | 16.67% | 0/30 | n/a | n/a | 0 | 0 |
| evaluation conflict | 6 | 0.00% | 0/33 | n/a | n/a | 0 | 0 |
| evaluation duplicate | 6 | 0.00% | 6/35 | n/a | n/a | 0 | 0 |
| evaluation fact | 6 | 0.00% | 0/33 | n/a | n/a | 0 | 0 |
| evaluation foreign | 6 | 0.00% | 0/0 | n/a | 100.00% | 0 | 0 |
| evaluation formula | 6 | 0.00% | 0/27 | n/a | n/a | 0 | 0 |
| evaluation unsupported | 6 | 0.00% | 0/27 | 0.00% | n/a | 0 | 0 |
| evaluation withdrawn | 6 | 0.00% | 0/0 | n/a | 100.00% | 0 | 0 |

Zero slots means undefined duplicate rate. Policy strata had no ranked gold. Each division includes all applicable cases, including misses.

## All four incomplete cases at six

- development-conflict-charge · A distractor about another pulse shares direction and the. The marked error ranks fourth. The corrective anchor shares only drift and falls outside six.
- evaluation-concept-parallel · The paraphrase about paths between common terminals and unequal voltages has no shared token with the needed potential difference sentence. Retrieval is empty.
- evaluation-conflict-parallel · A numerical page matches four terms, including common words. The valid correction is sixth and the error loses a one-token tie on branch.
- evaluation-formula-junction · The equation with ΣI_in and ΣI_out shares only a with the summation query. A worked example shares five terms and leads. This illustrates symbol and vocabulary mismatch, not proof that normalization alone would fix it.

## Other weaknesses

The unsupported motor speed question retrieves the motor input calculation on motor, the and is. The ambiguous divider prompt matches bottom, top and the without identifying a target. None of twelve unsupported questions yielded an empty list. No selected document was misattributed by identity. Repeated authorized passages accounted for twelve redundant slots. A positive retrieval alone cannot resolve ambiguity, establish factual support or prove resistance to prompt injection. Direct terminology was much stronger than conceptual paraphrases. Preserve these errors as a baseline.
