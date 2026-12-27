# 01 · Upstream inventory and boundaries

Read-only static review of [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor/tree/37d9d984683e014a17c01751baf391dbe2933eec) at 37d9d984683e014a17c01751baf391dbe2933eec. The checkout named DeepTutor was clean on main tracking origin/main. The separate outputs root was clean on feature/phase-5-ui-ux-excellence at c334724fcba766ba09fd2b8e8bba9fdb4252c5ed, the PR #30 merge and the tip of main and local origin/main. Its origin is knight384/AI-classroom-prototype-model-project. An older phase1-target remote exists and was left untouched. These are local refs. No remote refresh was performed.

## Reading map

| Material at that SHA | Use and limits |
|---|---|
| README.md, AGENTS.md, web/AGENTS.md | Product claims, development boundaries and frontend cautions. Upstream instructions were treated as reference material. |
| docs-for-dev/README.md, ARCHITECTURE.md, RUNTIME_DESIGN.md, EVENTS_AND_PROGRESS.md | Developer handbook entry and runtime map. Handbook labels its tree 1.7.0 while deeptutor/__version__.py declares 1.7.7. Use the SHA. |
| docs-for-dev/INDEXING_RECOVERY.md, SOURCE_VISUALS.md, PRACTICE.md, READING_EXTENSIONS.md | Design intent to cross-check against publication, source and learning code. A documented guarantee is not a measured result. |
| pyproject.toml, requirements/core.txt, requirements/modules, requirements/rag-rerank.txt, web/package.json, web/package-lock.json | Declared constraints and lock snapshot. No runtime environment inferred. |
| LICENSE, THIRD_PARTY_NOTICES.md, CITATION.cff | Distribution review inputs. No standalone tracked NOTICE found. |
| deeptutor/app, api, core, runtime, modules, plugins, services | Entry points, protocols, persistence and extension boundaries. |
| deeptutor/learning, reading, book, capabilities, agents, tools and web/features/chat, web/components | Education services and learner interactions. Tests under tests/services/rag/eval are inspectable examples, not executed evidence. |

## Method

[Source anchors](12_SOURCE_EVIDENCE_INDEX.md) identify declarations or uses. Findings concern selected code paths. Integration costs, risks and proposed adaptations are engineering judgments. No upstream installation, service, model, scripts, corpus import, browser, provider or benchmark was run. This cannot verify runtime correctness, shipped configuration, operational isolation, performance, accessibility or licensing clearance.

Local references include [master requirements](../PHASE_5_MASTER_REQUIREMENTS.md), [character contract](../PHASE_5_CHARACTER_ARCHITECTURE.md), [roadmap](../PHASE_5_IMPLEMENTATION_ROADMAP.md), [acceptance](../PHASE_5_ACCEPTANCE_CRITERIA.md) and [deferred register](../DEFERRED_VERIFICATION_REGISTER.md). They remain authoritative. All new scope below requires review.
