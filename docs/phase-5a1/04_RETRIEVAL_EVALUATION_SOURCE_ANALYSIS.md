# 04 · Reproducible passage evaluation

[Evidence](12_SOURCE_EVIDENCE_INDEX.md) S047–052 maps deeptutor/services/rag/eval. metrics.py and matching.py use standard-library imports. Review their exact dependencies and notices before copying. The orchestration is more coupled.

## What the scorer measures

Each retrieved rank has a collection of matched gold passage indices. Validate distinct gold IDs, index range and positive k at the adapter boundary.

| Function | Observed denominator and behavior | Important limitation |
|---|---|---|
| recall_at_k | Distinct gold IDs in the window divided by gold count, capped at one | Overlapping gold descriptions can double-credit one excerpt |
| precision_at_k | Nonempty ranks divided by actual returned ranks up to k | A short list can score perfectly. Also report fill rate |
| hit_at_k | One if any rank hits, zero otherwise | Misses incomplete multi-source evidence |
| reciprocal_rank | Inverse first hit rank. evaluate_hits passes cutoff | Report MRR at that cutoff even though key is mrr |
| ndcg_at_k | One gain per rank introducing any new gold. Discount by log2(rank+1) against an ideal of min(k, gold count) gains | One rank covering two gold passages earns only one gain |
| average_precision | At a rank adding fresh gold, add cumulative distinct gold divided by rank. Divide total by gold count and cap at one | This convention differs from binary per-document AP. Pin it when comparing MAP |
| aggregate_query_metrics | Arithmetic mean across supplied queries rounded to four decimals | Empty aggregate yields zeros. Treat no scored cases as invalid |

Hand-calculated check, not executed. For two gold passages with ranks A, A, miss, B at k=4, recall is 1, precision 0.75, hit and reciprocal rank 1, AP 0.75 and nDCG approximately 0.877. The repeated A raises precision without a second discounted gain.

## Matching and execution

S049 EvalCase accepts query, gold, ID and notes, forbids extra fields and supports JSON and JSONL loaders with duplicate-ID checks. S048 normalizes case and whitespace, accepts forward containment and guards reverse containment with minimum token count. Its fallback compares multiset token overlap divided by the shorter length, defaults 0.5 and four shared tokens. Tokenization favors ASCII words and digits plus CJK, Kana and Hangul characters. Test Greek notation, Indic scripts, unit conversions, minus signs, reordered clauses, repeated boilerplate and near-identical distractors. Always require authorized source identity before matching text.

S050 RetrievalEvaluator accepts search_fn, otherwise imports deeptutor.tools.rag_tool.rag_search. _extract_sources distinguishes ranked citation records from a single content fallback. Keep those populations separate. _error_message handles needs_reindex, error_type and error. Exceptions produce failed cases with zeroed query metrics. S051 aggregates scored cases only. A higher average with more failures may signal worse reliability. S052 diff_reports is a comparison pattern. Compare only aligned IDs and identical corpus, mode and cutoff. Never store raw learner text or exception payloads.

## Proposed offline design

1. Inventory the synthetic circuits, voltage and adversarial instruction cases in [study tests](../../apps/api/tests/test_study_documents.py) and [tutor tests](../../apps/api/tests/test_tutor_jobs.py). Existing checks are not a labeled benchmark. Have reviewers designate immutable document, page, offset and expected passage sets. Add hard negatives, same-text different-owner distractors, duplicate pages and withdrawn documents. Keep no-answer cases in a separate abstention and leakage suite.
2. Freeze fixture hash, extraction revision, stable IDs, query language, expected scope, ordering rules, scorer revision and cutoffs 1, 3 and 6. Invoke local retrieve on disposable authorized pages through a test adapter. Never call the upstream default search. Keep an independent holdout and separate model-free baselines.
3. Compare lexical control and a later approved challenger on identical ranks. Record per-case hits, missing evidence, misleading match, wrong page, empty result, wrong scope, operational failure and fallback. Report scored, failed and total counts, latency distribution and per-topic deltas. Any unauthorized evidence blocks adoption. Set improvement and latency targets before running.
4. Independently verify each claim against its passage, math, pedagogy and appropriate abstention. Retrieval quality cannot prove answer truth.

Upstream regression files under tests/services/rag/eval include test_eval_dataset.py, test_eval_matching.py, test_eval_metrics.py, test_eval_runner.py, test_eval_report.py, test_eval_diff.py and test_search_failure_envelope.py. Review cases for parity and attribution. No tests or upstream datasets were imported or run.

S124 is the default search boundary. S130-S136 locate individual upstream test oracles. The content fallback can use answer text when sources are absent. Never accept answer repetition as a ranked passage hit. Preserve true no-hit results separately from invalid index or service failures.
