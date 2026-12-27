# 04 · Offline retrieval protocol v1 proposal

## Inputs and relevance

Freeze the [case manifest](05_SYNTHETIC_EDUCATIONAL_BENCHMARK_SPECIFICATION.md) before scoring. Use the existing [retrieve function](../../apps/api/classroom/study_retrieval.py) behind a synthetic repository adapter. No provider, default upstream search, answer generation or background job is needed. Keep five-document, 500-character question, 800-character segment and six-result bounds. Order ties by document UUID, page and offset as today. Test k = 1, 3, 6 on a single ordered top-six result per query. Keep raw ranks including duplicates.

An answerable case has G positive evidence groups. Each group contains interchangeable approved source anchors. Independent required steps occupy separate groups. Relevance requires matching owner, authorized ready revision, page and containment of the reviewed minimum span. A valid label must have at least one eligible baseline window. If splitting prevents that, mark the case for adjudication before freezing. Never relabel after seeing rankings. An ambiguous case has a documented clarification target or belongs to the abstention cohort. Contradictions require both attributed sides, never a vote by frequency.

Let H_i be groups covered by rank i, U_i their cumulative union, r_i one when H_i is nonempty, and b_i one when rank i adds at least one new group. Let n = min(k, returned count). Missing ranks have zero gain. Invalid responses are failures. Unauthorized data is additionally a hard stop.

| Output | Definition |
|---|---|
| Gold coverage and recall@k | Per case, size of U_k divided by G. Macro recall averages cases equally. Also report micro coverage as sum of recovered groups over sum of required groups. |
| Precision@k | Primary sum of r_i divided by k. Label upstream returned precision separately as sum of r_i divided by n, zero when empty. Publish fill n/k. |
| Hit rate@k | Mean of indicator that U_k is nonempty. |
| MRR@k | Mean of inverse first relevant rank within k, else zero. |
| nDCG@k | Sum of b_i divided individually by log2(i+1), normalized by the sum of reciprocal log discounts through min(k,G). One gain per rank, even for multi-group hits. |
| MAP@k | Primary AP is sum over ranks with b_i=1 of cumulative fresh-rank count divided by i, then divide by min(k,G). Mean over cases. Report S047 AP separately, which sums size of U_i divided by i at fresh ranks, divides by G and caps at one. |
| Duplicate evidence | Across returned top-k slots, count each later occurrence of a repeated passage ID or a relevant hit adding no new group once. Divide by total returned slots. Report unavailable if no slots. Also flag identical text at distinct anchors for review. |
| Failure rate | Failed calls divided by scheduled calls including exceptions, timeouts, malformed responses, missing expected index, unavailable method and missing run rows. Report each cohort separately. |
| Empty rate | Successful empty responses divided by all scheduled calls. Report conditional empties over successful calls as a second value, undefined when none succeed. Expected access denial is a policy outcome, never an empty success. |
| Latency | Monotonic wall time from adapter invocation to materialized ranked list, denial or error. Report count, median and nearest-rank p95 by outcome, cold and warm separately. Preserve observed timeout duration and cutoff, label censored runs, never enter missing timings as zero. |

## Denominators and integrity

All frozen answerable cases stay in primary quality denominators. Failed and empty calls get zero quality. No-answer and policy probes have no invented gold. Report correct abstention or required denial over all scheduled cases in each cohort, including failures as incorrect. Count any wrong-owner or withdrawn exposure separately. A rejected illegal request must not count as a backend failure if rejection is the specified outcome. Valid unrelated hits on unsupported questions are false support risks. Keep answer correctness out of this measure. A missing fixture or contradictory adjudication invalidates the dataset run. A valid fixture missing from an index is an operational failure. No scored cases means unusable evidence.

Hand oracle for two groups with ranks A, A, miss, B, at k=4. Recall 1, precision 0.75, hit 1, reciprocal rank 1, AP 0.75, nDCG about 0.877 and duplicates 0.25. A second equally weighted failed query halves macro recall and MRR. One rank covering A and B at k=3 gives recall 1, fixed precision 1/3, returned precision 1, primary AP 0.5 and S047 AP 1. These are derived expectations only.

Store immutable case IDs, method, effective configuration, reason codes, rank identities, latencies and scores. Reject unmatched baseline IDs, changed policy or fallback silently substituting another method. Aggregate full precision before display rounding. Report both effect size and per-case regressions. Require separate factual entailment, worked solution and educational review.

## Adoption ladder

Keep lexical control. After approval implement measurement only. Then test BM25 with identical scope and passages. Preselect parameters on development cases, freeze before holdout. Proposed gate for promotion is at least five percentage points absolute macro recall@3 improvement with no MRR@3 loss, no safety failure, no new operational failures and warm p95 within 1.25 times control on the same host. Agree an absolute memory ceiling and validate repeatability before trials. With a small holdout show paired case counts and uncertainty, never infer population effectiveness.

Only persistent paraphrase misses justify semantic benchmarking. Require an approved local model and privacy, licensing and deletion evidence. Compare semantic alone before reciprocal-rank hybrid fusion. Reject any method that expands source scope, hides fallback, worsens hard negatives or breaches budgets. FAISS requires a demonstrated index-scale need. LlamaIndex needs adapter benefits beyond isolated helpers. Defer LightRAG and GraphRAG until multi-hop gains offset graph lifecycle costs. PageIndex needs hierarchical reading evidence and separate transfer review. Rerank only with high candidate recall and poor early ranking. Rewrite only for demonstrated vocabulary mismatch with negation, unit and language preservation.
