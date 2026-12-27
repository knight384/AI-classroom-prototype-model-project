# Freeze and separation

[Manifest](../../apps/api/experiments/retrieval/benchmark/manifest.json) was generated before lexical execution. Both partitions contain 60 cases, six per stratum, 36 answerable, 12 abstention and 12 permission cases. IDs encode partition, category and family. The adapter receives a constant blind ID and no category, grade or gold. Expected keys and labels never enter retrieval.

- Development uses charge, resistance, series, potential, ammeter and cells.
- Evaluation uses power, parallel, divider, junction, voltmeter and energy.

Each family stays on one side with its notes, numerical examples, distractors and copies. Category templates repeat across splits by design. Exact case-folded authored texts and identifiers are unique. The copied pages are within-family controls. After stripping the repeated fictional-error prefix, the closest cross-split main page pair by lower-case SequenceMatcher ratio was 0.6733, converting 250 mA versus 450 mV. The closest nonpermission questions scored 0.6111, asking for a meter serial number versus node diameter. Similar unit skills and control phrasing are intentional. No repeated cross-partition answer anchor identified. String comparisons cannot prove semantic independence. The 12 families are the independent units, not 120 independent learners.

SHA-256 hashes over canonical sorted-key compact JSON in author array order:

- Cases 9f54d094be69319af9f67691e8f442489bc638331ed78ae416f94a3d0f3a840e
- Corpus 5b7d0cd7d671cbf1a8333215f5058b3e496ab325fcc8b9c7f4710cfdabbd405d

Loader rejects drift against the manifest. Tests additionally pin both hashes and exercise split, source, page and question collisions. Evaluation ran for frozen baseline and reproducibility only. No tuning on scores. New challengers must be fixed before comparison. Do not treat these public baseline results as an unseen learner sample.
