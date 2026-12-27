# Phase 5A.2 · Source reuse review

**Decision requested.** Start with a separately approved offline measurement slice. Only S047's isolated numerical functions qualify for direct reuse. Keep its historical metrics distinct from the primary educational score. A similar sentence can come from a different owner or edition, and a first match may identify the wrong page. Restrict S048 to scoped diagnostics and adapt S078 to preserve ambiguity. No runtime migration or dependency addition is justified by this review.

## Baseline and method

At entry the outputs project was clean on feature/phase-5-ui-ux-excellence at f2ad8a6fb299aa380dbc0e95d77948e61fbb6480, merge of PR #31 with parents c334724 and be4a929. Local main and origin/main matched HEAD. The feature branch was one ahead of its own tracking ref. Origin is [the classroom project](https://github.com/knight384/AI-classroom-prototype-model-project). The separate legacy phase1-target remote was untouched. Foundation 52063923455 success is owner-reported.

Separate [DeepTutor](https://github.com/HKUDS/DeepTutor) main and origin/main matched 37d9d984683e014a17c01751baf391dbe2933eec, clean. Use source version 1.7.7 over handbook 1.7.0. All comparisons use local refs without fetching. Reviewed repository instructions, Phase 5 requirements and plans, deferred register, fourteen previous research documents, source definitions, imports, tests and manifests. Evidence describes static behavior. Compatibility is inferred. No source transfer, package installation, application changes, upstream execution or benchmark results.

## Requirement trace and findings

- Sections 1–5 and 19–22 map to this report, the [tracker](../PHASE_5_EXECUTION_STATUS.md), [decisions](01_FINAL_SOURCE_REUSE_CANDIDATE_MATRIX.md) and [source evidence](14_SOURCE_EVIDENCE_INDEX.md). Of 39 candidates, 1 direct subset, 12 limited modifications, 9 adapters, 9 references, 5 deferrals and 3 rejections. Six of the 22 potential reuse entries concern tests.
- Sections 5–6 map to [three priority analyses](02_CATEGORY_A_SOURCE_DEPENDENCY_ANALYSIS.md) and [36 adaptation decisions](03_CATEGORY_B_ADAPTATION_SPECIFICATION.md). Favor dataset validation, transparent failure accounting and compatible comparisons before retrieval changes.
- Sections 7–9 map to [scoring](04_RETRIEVAL_EVALUATION_ARCHITECTURE.md) and [synthetic design](05_SYNTHETIC_EDUCATIONAL_BENCHMARK_SPECIFICATION.md). Freeze 120 circuit cases plus separate operational probes. Measure lexical first, then challenge with BM25. No embedding stack.
- Sections 10–13 map to [versioned grounding](06_DOCUMENT_GROUNDING_AND_CITATION_INTEGRATION.md), [seven characters](07_CHARACTER_TUTOR_INTEGRATION_SPECIFICATION.md) and [educational scope](08_EDUCATIONAL_FEATURE_INTEGRATION_PLAN.md). Keep roles, memory and assessment authoritative.
- Sections 14–17 map to [compatibility](09_FRONTEND_AND_DEPENDENCY_COMPATIBILITY.md), [rights ledger](10_SOURCE_LICENSE_AND_PROVENANCE_MANIFEST.md) and [threat controls](11_SECURITY_AND_LEARNER_ISOLATION_REQUIREMENTS.md). Every source entry has provisional provenance. No final legal clearance.
- Section 18 maps to [sequence and rollback](12_IMPLEMENTATION_SEQUENCE_AND_ROLLBACK_PLAN.md) and [acceptance tests](13_INTEGRATION_ACCEPTANCE_TEST_PLAN.md). Keep the existing roadmap and 5A audit.

## Verification and review gate

Static checks cover Git connectivity and whitespace, pinned blob and symbol references, 39 decisions and rights rows, 36 B mappings, table structure, local links, scoped sensitive patterns and documentation-only status. Upstream remains clean. Application and lockfiles unchanged. No runtime, CI, penetration, usability or educational claims follow from these checks.

Owner decisions include excerpt rights and notices before transfer, evaluation placement, label reviewers and budgets, any additive contracts for source revisions or generated style, alternative role assignments and scope expansions. Preserve DV01–DV14, one graph worker per database and NO-GO for production and real pilots. Video remains deferred. Podcast and OCR await decisions. Stop for review with changes uncommitted.

Suggested commit after approval — docs: specify Phase 5A.2 DeepTutor reuse and integration boundaries
