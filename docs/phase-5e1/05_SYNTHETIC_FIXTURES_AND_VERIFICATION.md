# Fixtures and verification

[Scripted probes](../../apps/api/experiments/retrieval/fixtures.py) vary the ranking for one synthetic question about resistance. The same sentence appears under distinct document anchors. Nine cases include ideal, late, duplicate, empty, wrong-document, stale, foreign, withdrawn and unknown rankings. Four intentional invalid results, one empty, one duplicate among thirteen slots. These are scoring checks, never production retrieval quality.

[Tests](../../apps/api/tests/test_retrieval_e1.py) also exercise no gold, binary and graded gains, denial, malformed responses, missing cases, ties, ambiguity, validation, replay and JSON round trips. Hand oracle for grades 3, repeated 3, then 1 at k=3 gives precision 2/3, recall 1, AP 5/6, DCG 7.5 and IDCG 7 + 1/log2(3).

Two final CLI calls took 5.563s and 4.873s including startup, exit 0 both. Byte-identical Windows stdout SHA-256 654886dab817709146ed36ebe496acdc64f7a057ad813ba075225c360077cacf. At k=3 macro precision 0.222222, recall 0.333333, MRR 0.277778, hit 0.333333, DCG 2.140207, nDCG 0.280465 and MAP 0.268519.
