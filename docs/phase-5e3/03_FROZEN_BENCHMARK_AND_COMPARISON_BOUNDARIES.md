# Frozen E2 inputs and baseline

The original [manifest](../../apps/api/experiments/retrieval/benchmark/manifest.json), [catalog](../phase-5e2/evidence/catalog.json) and [quality file](../phase-5e2/evidence/quality.json) remain authoritative. The reference SHA in the E2 JSON identifies the original application baseline. E3 ran at PR #36 with those retrieval sources unchanged.

| Evidence | SHA-256 |
|---|---|
| E2 quality, original and replay | 8ac85f92abf3504347704dc22c53f352d45d793da84492292d91129c371f39a2 |
| E2 cases | 9f54d094be69319af9f67691e8f442489bc638331ed78ae416f94a3d0f3a840e |
| E2 corpus | 5b7d0cd7d671cbf1a8333215f5058b3e496ab325fcc8b9c7f4710cfdabbd405d |
| E3 comparison quality | fde2c331d8b78a3e8525d3e5e14589bbf57fdbcc27264758bc8cc425d2fc124c |

E2 replay regenerated the original file byte for byte in 3.944s inside the existing environment. The matched control also equalled every historical partition result and probe outcome. Timings are measured anew.

120 cases across 12 circuit families, 48 document records and 144 page anchors. Six families per side. Each 60-case partition has 36 answerable queries with 48 required groups, 12 ambiguous or unsupported queries and 12 denial requests. Twelve additional checks and twelve injected faults are outside these denominators. The scorer keeps failed answerable cases at zero. All approved cutoffs 1, 3 and 6 use unchanged E1 metrics.

Development validates the full frozen manifest for integrity but inserts only development families and ranks only development questions. The public E2 results were already known. This is a fixed comparison, not independent human validation or a fresh unseen population. No revisions to labels, primary text, membership or scoring.
