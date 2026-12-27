# E3 decision · controlled comparison recommended, no adoption

At evaluation k=3 the lexical engine found 40/48 groups and completed 29/36 answerable cases. Recall 0.819444 and MRR 0.773148 leave room to improve early positions. Common words outranking domain evidence justify testing term weighting. A zero-overlap paraphrase and high unsupported hit rate caution against expecting BM25 to solve abstention. No challenger was implemented or measured.

Preserve [predeclared criteria](../phase-5a4/03_RETRIEVAL_EVALUATION_IMPLEMENTATION_PLAN.md). Compare unchanged windows, owner filtering, label groups, tokenization, cutoffs, fixture order and hardware. Tune only on development. Freeze configuration, dependency review, implementation SHA and budgets before a paired evaluation. No tuning from held-out failures.

- Require at least +0.05 absolute evaluation macro recall@3 (at least 0.869444… from the exact baseline), no MRR@3 loss, no new operational failures or disclosure, no worse hard negatives and repeatable ranks.
- Warm p95 must stay ≤1.25× matched control. Incremental peak memory ≤32 MiB. Repeat in fresh matched processes, retain tail variation and account for build cost.
- Additional proposals requiring approval before held-out evaluation: retain at least 29 complete evaluation cases at three, no new abstention misses by case, no newly missed exact facts, at least one additional complete conceptual or formula case, all 24 core denials and both operational suites unchanged. Require documented maintenance and licensing disposition even if all scores pass.
- Report paired case deltas and family-level uncertainty. Small samples and public v1 labels prevent claims about learners or an unseen population. Independent educational review remains open.

Without owner approval retain lexical. No implicit authorization for BM25, semantic search, model downloads or deployment.
