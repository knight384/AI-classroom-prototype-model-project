# E2 · Frozen lexical baseline

Verified initial clean outputs checkout on feature/phase-5-ui-ux-excellence, one ahead of its feature tracking ref. PR #35 merge d38d076d48da33752821a6b4f72f819fc12aaacb with parents f0fb00d and 7f4ab98. Local main and origin/main matched HEAD. Exact SHA push lookup verified [Foundation 52118218034](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/52118218034) successful. DeepTutor main unchanged at 37d9d984683e014a17c01751baf391dbe2933eec.

**Recommendation.** Retain the existing production engine. A separately approved BM25 comparison is justified for ranking errors. Treat unsupported retrieval as its own problem. At k=3 overall recall was 84.03%, complete support 59/72, evaluation recall 81.94%. Abstention was only 3/24. Denial was 24/24. No independent educational sign-off, learner effectiveness study or production capacity result.

## Implementation and verification

The new benchmark package contains the compiler, original input and manifest, in-memory repository adapter, operational checks and report CLI. Existing E1 and production files unchanged. See [focused tests](../../apps/api/tests/test_retrieval_e2.py). Windows 11, Python 3.12.14, locked environment.

| Command or check | Observed result | Exit |
|---|---|---|
| python -m pytest -q tests/test_retrieval_e1.py tests/test_retrieval_e2.py --tb=short | 31 passed in 11.36s | 0 |
| python -m pytest -q -ra --tb=short with disposable PostgreSQL 18.7, SQLite and temporary JUnit output | 316 passed in 1758.11s, no failures or skips. Database stopped | 0 |
| Full suite JUnit subsets, summed test times | E1 22 in 0.263s, E2 9 in 27.249s, study documents including citations 2 in 32.649s, Office 5 in 4.280s, retention 2 in 11.962s, tutor jobs 4 in 36.919s, existing evaluation 5 in 0.036s | 0 parent |
| Two CLI runs and comparison | 9.874s and 8.652s, identical quality bytes. 12 isolation/diagnostic checks and 12 expected injected failures outside 120 cases | 0 |
| ruff check . and ruff format --check . | Clean in 0.134s and 0.305s, 171 files. Initial unused loop variable corrected | 0 |
| Recreate OpenAPI in memory, compare checked-in JSON, generate Case, Report, Family and Document schemas | Match in 22.971s. No backend static type checker configured | 0 |
| openapi-typescript 7.13.0 using existing staged tools with matching normalized lock | 2.6s generation to scratch, checked-in types match after newline normalization | 0 |
| Offline uv lock --check and uv sync --check --locked | 77 resolved in 35ms, sync resolution 6ms, 75 checked in 187ms. No changes | 0 |

Subsets overlap. No known unresolved intermittent test failure. Browser suites deferred to hosted CI because no production runtime, API or UI changed. No package additions. One graph worker per database remains mandatory. Existing ownership, grading, receipts, LangGraph checkpoints, learner memory, FSRS and recovery safeguards remain unchanged. DV01–DV14 open. Production and real pilot NO-GO. Video deferred, podcast and OCR pending. Stop before E3 with work uncommitted.

## Evidence guide
- [01 SYNTHETIC EDUCATIONAL BENCHMARK ARCHITECTURE](01_SYNTHETIC_EDUCATIONAL_BENCHMARK_ARCHITECTURE.md)
- [02 CORPUS AND DATASET PROVENANCE](02_CORPUS_AND_DATASET_PROVENANCE.md)
- [03 RELEVANCE JUDGMENT AND ADJUDICATION POLICY](03_RELEVANCE_JUDGMENT_AND_ADJUDICATION_POLICY.md)
- [04 DATASET PARTITION AND LEAKAGE VALIDATION](04_DATASET_PARTITION_AND_LEAKAGE_VALIDATION.md)
- [05 LEXICAL RETRIEVAL ADAPTER](05_LEXICAL_RETRIEVAL_ADAPTER.md)
- [06 BASELINE RETRIEVAL EVALUATION RESULTS](06_BASELINE_RETRIEVAL_EVALUATION_RESULTS.md)
- [07 CATEGORY LEVEL FAILURE ANALYSIS](07_CATEGORY_LEVEL_FAILURE_ANALYSIS.md)
- [08 OPERATIONAL FAILURE AND SOURCE ISOLATION TESTS](08_OPERATIONAL_FAILURE_AND_SOURCE_ISOLATION_TESTS.md)
- [09 RETRIEVAL PERFORMANCE REPORT](09_RETRIEVAL_PERFORMANCE_REPORT.md)
- [10 E3 BM25 DECISION AND HANDOVER](10_E3_BM25_DECISION_AND_HANDOVER.md)
