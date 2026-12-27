# Source-aware matching

Strict synthetic aliases only. One current revision per document. Query selects up to five documents. A selection outside the owner’s ready set must expect denial. Reject contradictory labels, duplicate document IDs, duplicate chunk keys or spans, inconsistent group grades and ineligible gold before evaluating.

A passage binds document, revision, chunk, one-based page, zero-based offset and length 1–800. The catalog must include grade-zero distractors. Explicitly equivalent anchors share a group. Identical wording does not establish relevance.

First applicable diagnostic wins per slot. Check unknown source, foreign owner, withdrawn or pending state, unselected source, stale revision, unknown chunk and ambiguous coordinate mismatch in order. Count invalid slots, then zero the whole answerable response at every cutoff, even for invalid evidence below k. Any unauthorized exposure blocks promotion. This offline policy cannot authorize production reads or citations.
