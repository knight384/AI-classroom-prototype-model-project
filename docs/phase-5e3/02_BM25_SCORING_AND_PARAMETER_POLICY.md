# Scoring and predeclared policy

A document in the scoring formula is one eligible E2 passage. Tokenize with the classroom WORD pattern and Unicode casefold. Sort distinct query terms for deterministic summation. No stemming, stop-word removal, synonym expansion, symbol rewrite or minimum confidence threshold.

Let N count nonempty selected windows, L the token count of a window, A the mean token count across those windows, f the within-window frequency and d the number of windows containing the term. For each matching query term add

```text
ln(1 + (N - d + 0.5) / (d + 0.5)) × f × (k1 + 1)
--------------------------------------------------
           f + k1 × (1 - b + b × L/A)
```

Positive IDF preserves the overlap eligibility policy. Repeats saturate. b=0 disables length normalization. Require finite 0 < k1 ≤ 10 and 0 ≤ b ≤ 1. Empty query terms or all-zero lengths give no positive scores. Sort positive scores descending then native document UUID and page. Each frozen page is a single window at offset zero. Reject oversized pages instead of changing segmentation. Keep six. Represent ranks by negative ordinal as E2 does. Equivalent evidence stays in its original slots and receives credit once under E1. No raw score is a probability.

## Policy fixed before measurement

[Policy code](../../apps/api/experiments/retrieval/comparison/policy.py) enumerates (1.2, 0.75), (0.8, 0.75), (1.6, 0.75), (1.2, 0). The first is the conventional reference. The next two vary saturation. The last isolates length normalization. Only the 60 development cases enter selection. Require valid sources, zero failures, full denial accuracy and no individual policy losses. Maximize Recall@3 then MRR@3 then nDCG@3 then earlier grid position. No speed-based tie breaking.

For held-out advancement require simultaneous +0.05 absolute recall, nondecreasing MRR, mean warm p95 ratio ≤1.25, peak increment ≤32 MiB, no authorization or operational regression and no lost correct abstention across either partition. Report category trade-offs separately. No post-result changes.
