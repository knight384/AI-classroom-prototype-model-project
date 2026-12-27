# E3 · Isolated comparison

The [runner](../../apps/api/experiments/retrieval/comparison/run.py) launches one fresh Python child per engine and configuration. Every child opens the E2 in-memory SQLite store, loads eligible synthetic records and calls either the unchanged E2 lexical adapter or the [BM25 candidate](../../apps/api/experiments/retrieval/comparison/bm25.py). Both use TutorQuestion, the repository filter, a second authorized read and E1 ranking judgments via the E2 summarizer. The summarizer's internal adapter label is lexical-v1 for historical reasons. E3 discards that field and identifies engines explicitly in the outer report.

Only a blind query ID, synthetic owner, selected document IDs and question reach ranking. Grades, family labels and expected outcomes remain outside. Candidate statistics are ephemeral, computed after authorization per query. No global index, cross-owner statistics, generated fallback or runtime dispatcher. No production import of experiments.

## Reproduction

From apps/api use a fresh directory. Run the commands in order. Do not overwrite published snapshots.

```powershell
uv run --locked --no-sync python -m experiments.retrieval.comparison.run tune ../../../work/e3-review
uv run --locked --no-sync python -m experiments.retrieval.comparison.run compare ../../../work/e3-review
Get-FileHash ../../../work/e3-review/quality.json
```

The first stage creates the development reports and [freeze](evidence/freeze.json). The second verifies the selected configuration, grid, implementation hashes and development digest before running two lexical and two candidate processes. It fails closed on baseline mismatch or ranking drift. A valid rejection is a successful experiment. Use [decision evidence](evidence/resources.json) to distinguish that outcome.

Independent Python implementation using existing dependencies. No DeepTutor source, models, assets, services or additional packages. Read-only upstream revision 37d9d984683e014a17c01751baf391dbe2933eec. Native engineering and tests were used. No installed retrieval or Python benchmarking specialist offered a concrete benefit.
