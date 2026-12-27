# Authorization and fault findings

All 24 benchmark denial cases were correctly rejected by both engines. All six mixed requests per denial stratum reject the entire selection. Neither engine produced an invalid anchor, stale revision, unauthorized record or unexpected operational failure.

| Evidence layer | Checks and observed result |
|---|---|
| Real SQLite StudyRepository read | Mixed lookup returned only authorized ready records. The two guarded adapters reject partial matches before ranking |
| Candidate adapter | Foreign, mixed, absent, withdrawn and empty selections returned no passages. Malformed UUID raised before search. Synthetic withdrawal is an absent record |
| E1 diagnostics | Stale revision, ambiguous offset, unknown passage, duplicate credit and invalid envelope behaved as expected |
| Injected calls | Three each of timeout, malformed result, missing output and exception yielded the four expected classifications |

The twelve named checks and twelve fault calls matched E2 exactly. See each engine's operational field in [quality](evidence/quality.json). Within the isolated child the probe module's adapter reference is temporarily rebound to the measured callable. Actual repository reads and ranker calls are not mocked. Failure injections exercise the evaluator, not a real outage. The candidate compares both authorized reads before computing statistics. A separate test changes the second read and verifies denial. Synthetic digest binding does not replace production publication fencing.

No confirmed application security defect. Authentication tokens, concurrent production revocation, prompt execution and model behavior are outside this microbenchmark. Inert injection text is just a distractor. Keep source revalidation before generation, during fenced publication and at display.
