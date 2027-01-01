# Version 1 contract

GET returns revision (UUID or null), settings and unavailable. POST accepts revision and complete settings only. Reject unknown fields and unsupported versions. Use the [schema](../../apps/api/classroom/storage/preferences.py) and generated contracts for clients.

| Field | Allowed | Default |
|---|---|---|
| version | integer 1 | 1 |
| guide | null or validated collection and character keys | role defaults |
| narration / text_only | strict booleans | true / false |
| speed | 0.75, 1, 1.25, 1.5 | 1 |
| volume | integer tenths 0–10 | 10 |
| language | en | en |
| voice | null or 64 lowercase hex characters | automatic |

Existing learners without rows have the same defaults as new learners. An unreadable version returns safe settings with an unavailable notice and preserves the revision. A future version needs an explicit reader and upgrade policy before rollout.
