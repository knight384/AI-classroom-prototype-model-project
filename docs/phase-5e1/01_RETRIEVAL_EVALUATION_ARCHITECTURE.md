# E1 · Offline evaluation

From apps/api run `uv run --locked --no-sync python -m experiments.retrieval`. One report goes to stdout. The experiment has no provider, service, database, migration, web or worker dependency.

[Contracts](../../apps/api/experiments/retrieval/contracts.py) define frozen inputs and outputs. A Case pairs a Query with current synthetic source inventory, closed relevance judgments and answer, abstain or deny expectation. The [runner](../../apps/api/experiments/retrieval/runner.py) gives only the query to the adapter, validates scored anchors against the catalog and then computes per-query and aggregate metrics. Use the existing [E1 plan](../phase-5a4/03_RETRIEVAL_EVALUATION_IMPLEMENTATION_PLAN.md) with duplicate handling clarified in 02.
