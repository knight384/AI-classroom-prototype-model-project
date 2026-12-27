# E2 · Circuit retrieval benchmark

Version circuits-v1 measures authorized passage ranking, not answers, mastery or educational effectiveness. No production instrumentation. [Dataset](../../apps/api/experiments/retrieval/benchmark/dataset.py) compiles frozen author records to E1 Case, Query, Source, Judgment and Passage. [Adapter](../../apps/api/experiments/retrieval/benchmark/adapter.py) feeds the real lexical function. [Runner](../../apps/api/experiments/retrieval/benchmark/run.py) materializes results and calls the unchanged E1 scorer for overall, partition and category statistics. [Probes](../../apps/api/experiments/retrieval/benchmark/probes.py) run separately.

From apps/api run the following with a fresh output directory. Existing directories are refused to protect snapshots.

```powershell
uv run --locked --no-sync python -m experiments.retrieval.benchmark.run ../../../work/e2-replay
Get-FileHash ../../../work/e2-replay/quality.json
```

Compare the deterministic [quality snapshot](evidence/quality.json) separately from [environment and timing](evidence/performance.json). The report includes ordered chunk IDs, E1 metrics, fingerprints, corpus size, results and probe outcomes. The baseline SHA identifies the production reference before this uncommitted experiment. Repeat mismatches and errors are retained. A missing adapter result costs the query. CI must inspect policy accuracy independently of command success.

No runtime package, upstream code, migrations, production edits or credentials. Read-only HKUDS/DeepTutor 37d9d984683e014a17c01751baf391dbe2933eec was a historical design reference only. [Rights review](../phase-5a2/10_SOURCE_LICENSE_AND_PROVENANCE_MANIFEST.md) still applies before any future transfer. Native Python, existing SQLAlchemy, Pydantic, pytest and Ruff were sufficient. Installed skill inventory supplied no relevant retrieval-specific capability.
