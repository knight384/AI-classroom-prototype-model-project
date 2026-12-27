# Frozen lexical quality

[Quality JSON](evidence/quality.json) uses the first complete pass. Each partition contains 36 answerable queries requiring 48 evidence groups. MRR, MAP and other ranking means include every answerable query. Groups is summed recovery, Complete counts queries with every required group. Precision divides by k even for short lists.

| Cohort | k | P | R | MRR | DCG | nDCG | MAP | Hit | Groups | Complete |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Combined | 1 | 0.7361 | 0.5903 | 0.7361 | 4.8194 | 0.6885 | 0.7361 | 0.7361 | 53/96 | 32/72 |
| Combined | 3 | 0.3750 | 0.8403 | 0.7917 | 6.3245 | 0.7741 | 0.7604 | 0.8611 | 81/96 | 59/72 |
| Combined | 6 | 0.2130 | 0.9583 | 0.8164 | 6.7185 | 0.8257 | 0.7927 | 0.9722 | 92/96 | 68/72 |
| development | 1 | 0.7500 | 0.5972 | 0.7500 | 4.8056 | 0.6865 | 0.7500 | 0.7500 | 27/48 | 16/36 |
| development | 3 | 0.3796 | 0.8611 | 0.8102 | 6.3766 | 0.7821 | 0.7778 | 0.8889 | 41/48 | 30/36 |
| development | 6 | 0.2176 | 0.9861 | 0.8356 | 6.8167 | 0.8388 | 0.8137 | 1.0000 | 47/48 | 35/36 |
| evaluation | 1 | 0.7222 | 0.5833 | 0.7222 | 4.8333 | 0.6905 | 0.7222 | 0.7222 | 26/48 | 16/36 |
| evaluation | 3 | 0.3704 | 0.8194 | 0.7731 | 6.2725 | 0.7661 | 0.7431 | 0.8333 | 40/48 | 29/36 |
| evaluation | 6 | 0.2083 | 0.9306 | 0.7972 | 6.6203 | 0.8126 | 0.7718 | 0.9444 | 45/48 | 33/36 |

Empty rate uses all calls including policy probes. Duplicate rate counts later occurrences of an evidence group over all returned slots across the full six-position list. Abstention is successful empty retrieval over ambiguous and unsupported queries only. Denial is correct refusal over permission cases. No adapter failures or changed rows in five warm passes.

| Cohort | Calls | Empty | Redundant / slots | Abstain | Deny | Invalid | Stale |
|---|---:|---:|---:|---:|---:|---:|---:|
| Combined | 120 | 3.33% | 12/451 | 12.50% | 100.00% | 0 | 0 |
| development | 60 | 3.33% | 6/220 | 16.67% | 100.00% | 0 | 0 |
| evaluation | 60 | 3.33% | 6/231 | 8.33% | 100.00% | 0 | 0 |

Four empty responses comprise three correct abstentions and one unanswered conceptual case. The 21 nonempty abstention misses are false support risks even with zero invalid source counts. The two groups are different difficulties, not a training effect. No educational outcome or model answer was measured.

Two clean CLI processes exited 0 in 9.874s and 8.652s. Windows quality file SHA-256 8ac85f92abf3504347704dc22c53f352d45d793da84492292d91129c371f39a2 in both runs. Two additional memory checks reproduced that hash. No score-based edits.
