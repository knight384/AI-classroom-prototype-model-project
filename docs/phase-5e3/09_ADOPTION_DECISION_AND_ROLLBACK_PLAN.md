# Decision B · Retain deterministic lexical retrieval

Use unrounded evaluation values from [quality](evidence/quality.json) and [resource decision](evidence/resources.json). All seven conditions were conjunctive.

| Gate | Measurement | Verdict |
|---|---|---|
| Recall@3 gain ≥0.05 | 0.8194444444444444 → 0.875, gain 0.0555555555555556 | Pass |
| MRR@3 cannot decrease | 0.7731481481481481 → 0.7546296296296297 | **Fail** |
| Warm p95 ratio ≤1.25 | 0.8838024035312744 | Pass |
| Added process peak ≤33,554,432 bytes | −188,416 bytes | Pass |
| No authorization regression | 24/24 denials, zero invalid sources | Pass |
| No new failures | Identical probe outcomes, zero measured errors | Pass |
| No individual abstention regression | Same three correct IDs, no losses | Pass |

BM25 reached complete support more often at three, yet it demoted useful first results. The first-hit regression is sufficient for rejection. No retuning, threshold relaxation or production integration is proposed. Do not interpret the small process memory difference as a proven saving.

There is no production switch to undo. Leave the experimental files isolated, keep the frozen evidence and use the current lexical route unchanged. If future maintenance removes the experiment, remove only its dedicated package and tests through a reviewed change. No migrations, credentials, index cleanup or learner data changes.
