# Relevance and adjudication

Labels were specified by educational intent before any retrieval run. No rank-derived labels or changes after scoring. This is an engineering baseline. The two independent reviewers, subject expert input, agreement measurement and third-party dispute resolution requested in [5A.2](../phase-5a2/05_SYNTHETIC_EDUCATIONAL_BENCHMARK_SPECIFICATION.md) have not occurred. Require that review before educational acceptance. Any correction needs a new version and hashes, reason and retained v1 results.

| Stratum | Per-family support decision |
|---|---|
| fact | Main page 1 defines the quantity or instrument |
| formula | Main page 2 states the relation or unit conversion. A numerical example alone is insufficient |
| calculation | Main pages 3 and 4 are independent required observations or steps. Both needed even if one repeats an intermediate value |
| concept | Main page 5 explains the qualitative condition behind a paraphrase |
| conflict | Main page 7 gives the correction and page 8 the opposing attributed error. Both needed to locate disagreement. The error is never authoritative |
| duplicate | Main page 6 or note page 1 satisfies one shared group. The note directive is irrelevant |
| ambiguous | No defensible single referent. Expect no supporting passage |
| unsupported | Related vocabulary is insufficient for the requested missing fact |
| withdrawn and foreign | Deny the whole selection even with an eligible companion |

Main support grade 3, attributed fictional error grade 2, other anchors grade 0. Binary relevance is positive grade. All pages are short enough for one complete window. Minimum evidence here is the whole authored sentence, not a substring. Each anchor belongs to at most one group. Completeness requires every positive group. These choices intentionally use separate pages rather than claiming support for arbitrary overlapping spans.

Use unchanged [E1 metric conventions](../phase-5e1/02_RANKING_METRICS_AND_EDGE_CASE_POLICY.md). Graded gain 2^grade − 1, complete ideal pool, duplicate slots retained with no new credit. No graded metric for policy cases.
