# 02 · Isolation review of the original A candidates

Static analysis only. [14](14_SOURCE_EVIDENCE_INDEX.md) pins paths, imports and test leads. All three inherit [the attribution and modification rules](10_SOURCE_LICENSE_AND_PROVENANCE_MANIFEST.md). No service, database, authenticated user or environment variable is required for the extracted functions. The enclosing Python packages are materially different.

## S047 · Direct numerical subset

Proposed home apps/api/experiments/retrieval/rank_metrics.py. Preserve Hits, _require_k, _window, recall_at_k, precision_at_k, reciprocal_rank, hit_at_k, average_precision, _dcg, ndcg_at_k, QueryMetrics and evaluate_hits. Include only needed annotations, collections.abc Collection and Sequence, dataclasses and math. Retain metric_keys if exposing the upstream display convention. Exclude aggregate_query_metrics and display serialization from the primary protocol. No new package. Small extraction, moderate independent review.

Call evaluate_hits(query_id, hits, gold_count, k) with ordered rank sets of validated zero-based gold indices. Reject negative, out-of-range, boolean or non-integer indices, invalid cutoffs, malformed lists and duplicate gold IDs before scoring. Upstream cutoff coercion and score capping must not mask invalid inputs. Require a positive gold count for ranked comparisons. Neither precision on short lists nor the upstream AP convention is interchangeable with the stricter local benchmark. Preserve the isolated calculations unchanged for parity and use a separate adapter for alternate metrics. Keep both series named.

Use S132 perfect, late-first-hit and all-miss cases. Independently verify duplicates, short lists, rank ties, two correct facts in one span, all failures and invalid cutoffs. Rollback by detaching this offline scorer and preserving the versioned results, never by changing live retrieval.

## S048 · Limited modification

Proposed home apps/api/experiments/retrieval/passage_matching.py. Reuse normalize_text, tokenize, _WHITESPACE, _TOKEN, MatchPolicy, MatchResult, GoldPassage, _overlap, RelevanceMatcher and their two threshold constants. Retain re, Counter, dataclass and needed typing imports. Exclude source_text and generic record probing. Read the explicit StudySource text field only after source-scope validation. Reject blank gold entries before indexing. Do not import the eval package. Moderate adaptation, no install.

The forward substring branch can match a short term inside an unrelated word. Reverse containment needs at least four tokens by default. Otherwise multiset intersection is divided by the shorter token count with threshold 0.5 and minimum four shared tokens. ASCII alphanumerics plus selected East Asian ranges do not preserve every script or mathematical operator. Compare exact document, revision and approved span first. Use text overlap as a separate diagnostic with a disagreement queue. Never silently use it as the authority for gold labels or permission. Test S131 containment, case folding, whitespace and policy rejection alongside Greek symbols, differently signed equations, distractors and identical content under another owner. Rollback disables similarity reporting without changing the exact oracle.

## S078 · Limited modification

Proposed home apps/api/classroom/selection_ranges.py after review. Preserve normalized_with_map and adapt selection_range to enumerate overlapping occurrences and return explicit unique, ambiguous, absent or invalid outcomes. The original text.find branches select the first match. Map normalized starts and exclusive ends back to the exact source. Keep the dependency-free string operations. Exclude evidence_key, grounding_context, grounded_prompt, reading extension types, JSON and regex helpers. In particular removing hyphens can erase a minus sign. Medium effort because browser and Python offsets differ.

tests/reading/test_grounding.py uses literal whitespace and a long prefix fixture. The second test concerns the excluded context helper. Add multi-page repeats, whitespace-only selection, surrogate pairs, combining marks, equations, stale revisions and selection withdrawal. See [06](06_DOCUMENT_GROUNDING_AND_CITATION_INTEGRATION.md). Rollback removes the selection affordance, retaining authorized page previews and ordinary questions.

## Package initialization trap

deeptutor/services/__init__.py loads path services. services/rag/__init__.py imports factory, routing and service. eval/__init__.py also reexports dataset, diff, reports and runner. The latter imports Pydantic-backed dataset types and can lazily invoke rag_search. The reading package initializer loads storage, extraction and export modules even though _grounding's ReadingContext is type-only. Running a package import to reach a small function would enlarge the trust boundary. If approved, extract named definitions with notices into leaf modules, redirect test imports and verify import isolation with networking denied and upstream absent. No symlink, PYTHONPATH dependency, runtime fetch or upstream initialization.
