# Handover after owner approval

Freeze the [E2 benchmark](../phase-5a2/05_SYNTHETIC_EDUCATIONAL_BENCHMARK_SPECIFICATION.md) with independent labels, disjoint source families and separate corpus and adapter hashes. Run unchanged lexical retrieval on synthetic pages. Materialize async results locally as Response objects keyed by case ID. Measure cold and warm retrieval separately from evaluator overhead.

Label all eligible windows including negatives. E1 supports one group per anchor. Adjudicate overlapping evidence before freezing or version the scorer for multi-group coverage. Never duplicate a passage to simulate multiple gains. Use binary mode for fresh binary gain. Add paired manifest checks, micro coverage and uncertainty at E2. Keep denied and unsupported cases separate. Reject any safety regression.

No E2 benchmark, BM25, semantic retrieval or character changes implemented.
