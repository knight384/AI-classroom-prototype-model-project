# Operational probes outside the core 120

[Probe implementation](../../apps/api/experiments/retrieval/benchmark/probes.py) and operational object in [quality evidence](evidence/quality.json). Two different sets are kept separate to cover both prescribed fault counts and isolation checks.

| Layer | Probe | Observation |
|---|---|---|
| Real StudyRepository read | Mix ready, other-owner and absent documents | Only the two authorized ready records returned |
| Adapter full-selection guard over real reads | Foreign only, mixed, unknown valid UUID, withdrawn snapshot | Four denials, no partial evidence |
| Adapter with no selected documents | Empty collection | Empty success |
| UUID preparation | Malformed input | ValueError before retrieval |
| E1 diagnostic layer | Wrong revision, wrong offset, unknown passage, repeated evidence and malformed response | All five checks passed. Invalid results lose credit, duplicate remains in position |

12/12 checks passed. The core additionally includes 12 cross-owner and 12 withdrawal denials with half of each containing a valid companion. This is evidence for the read filter and the adapter's full-set check only. An absent withdrawn record models the post-delete snapshot. No concurrent publisher or session attack was simulated by this benchmark. Existing service tests cover authenticated operations separately. No confirmed application security defect observed.

The twelve fault calls reused twelve development IDs in a separate E1 report. Three raised TimeoutError, three returned malformed hits, three returned no result record and three raised an adapter exception. All twelve produced their expected failure codes with no generated fallback. Missing record represents unavailable output in this index-free engine. These are injections, not actual outages or new educational cases. No policy credit is given for an exception.
