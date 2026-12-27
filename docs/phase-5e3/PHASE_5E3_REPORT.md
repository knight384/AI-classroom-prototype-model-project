# Phase 5 E3 · Controlled BM25 comparison

**B. Retain lexical retrieval.** With k1 = 0.8 and b = 0.75, held-out Recall@3 rose from 81.94% to 87.50%, but MRR@3 fell from 77.31% to 75.46%. Four first hits fell to second place. Complete evidence at three rose from 29/36 to 31/36. nDCG improved slightly while MAP fell. The mandatory reciprocal rank floor failed. No further tuning or integration recommended.

## Repository and scope

Started clean on feature/phase-5-ui-ux-excellence at 2b55dfb1dfe5eda8d03de8058cf1d429a3194e40, matching main and origin/main after PR #36 (parents d38d076 and 9b9ed08). One ahead of its own remote tracking branch. Origin https://github.com/knight384/AI-classroom-prototype-model-project.git. Foundation push 52144456431 succeeded for that revision. That run predates these local changes.

The new [experimental package](../../apps/api/experiments/retrieval/comparison/) contains __init__.py, bm25.py, policy.py and run.py. [Focused tests](../../apps/api/tests/test_retrieval_e3.py) exercise the mathematics, isolation and decision rules. Five JSON evidence files and eleven Markdown documents accompany the execution tracker update. All changes left unstaged for review. No production imports, new dependencies, copied third-party implementation, API changes or data migrations.

## Evidence

- [01 Bm25 Experimental Architecture](01_BM25_EXPERIMENTAL_ARCHITECTURE.md)
- [02 Bm25 Scoring And Parameter Policy](02_BM25_SCORING_AND_PARAMETER_POLICY.md)
- [03 Frozen Benchmark And Comparison Boundaries](03_FROZEN_BENCHMARK_AND_COMPARISON_BOUNDARIES.md)
- [04 Development Parameter Evaluation](04_DEVELOPMENT_PARAMETER_EVALUATION.md)
- [05 Held Out Retrieval Comparison](05_HELD_OUT_RETRIEVAL_COMPARISON.md)
- [06 Category Level And Abstention Analysis](06_CATEGORY_LEVEL_AND_ABSTENTION_ANALYSIS.md)
- [07 Authorization And Operational Verification](07_AUTHORIZATION_AND_OPERATIONAL_VERIFICATION.md)
- [08 Performance And Resource Comparison](08_PERFORMANCE_AND_RESOURCE_COMPARISON.md)
- [09 Adoption Decision And Rollback Plan](09_ADOPTION_DECISION_AND_ROLLBACK_PLAN.md)
- [10 Grounded Character Tutor Retrieval Handover](10_GROUNDED_CHARACTER_TUTOR_RETRIEVAL_HANDOVER.md)

## Verification

| Check | Outcome | Exit |
|---|---|---|
| Reproduce 120 lexical cases | Byte-identical quality in 3.944 s | 0 |
| Development | Control and four candidates, 60 cases each, zero unexpected failures | 0 |
| Fixed comparison | Four processes, 2,880 timed calls, exact repeated quality and 24/24 probe outcomes per engine | 0 |
| Initial focused pytest | 45 passed, 1 failed in 13.42 s. Test term conventional also matched distractors | 1 |
| Corrected focused pytest | 22 E1 + 9 E2 + 15 E3 passed in 10.63 s after using points for the intended two-page fixture. No benchmark or scoring changes | 0 |
| Full backend with SQLite and disposable PostgreSQL 18.7 | 331 passed in 445.13 s, exit 0 | 0 |
| Ruff check / format check | Clean in 0.152 s / 176 files formatted correctly in 0.172 s | 0 |
| OpenAPI and schema checks | Identical application schema and valid experimental schemas in 9.464 s | 0 |
| Generated TypeScript | Existing openapi-typescript 7.13.0 matched lock and regenerated equivalent contract in 568.8 ms | 0 |
| Offline uv lock and locked sync checks | 77 resolved in 3 ms and 75 checked in 54 ms, unchanged | 0 |
| Final local review | 44 local links, tables, scoped sensitive patterns, Git whitespace including new files, frozen hashes and clean DeepTutor at pinned revision passed in 3.511 s before result insertion | 0 |

Use the reproduction commands in 01. Individual process preparation, latency and throughput are recorded separately from deterministic output. End-to-end tune and compare wall times were not recorded. Frontend and browser regression deferred to hosted CI because the shared contract and application runtime are unchanged.

## Limits and next step

The mean warm p95 ratio was 0.884 and maximum process peak difference was −188,416 bytes. Host variation limits performance inference. Both engines denied 24/24 prohibited requests and correctly abstained on just 3/24 insufficient queries. Require source sufficiency, clarification and explicit handling of conflict before grounded character explanations. Independent educational validation remains open.

Maintain one graph worker per database. DV01–DV14 remain open. Production and real pilot remain NO-GO. Educational video deferred, podcast and OCR pending. Stop here pending separate approval for Phase 5G.1 Character Registry and Personality Contracts.

Suggested commit after review — `feat: evaluate BM25 retrieval against frozen educational benchmark`.
