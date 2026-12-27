# 10 · Per-source provenance and rights ledger

The following common fields apply to **every** S row below. Origin https://github.com/HKUDS/DeepTutor at 37d9d984683e014a17c01751baf391dbe2933eec. Source paths and Git blob identifiers below refer to the upstream tree. Proposed destinations are design labels, not files created. Rights status P means provisional for review, no clearance. No source transfer is authorized.

- P inherits the [root LICENSE](https://github.com/HKUDS/DeepTutor/blob/37d9d984683e014a17c01751baf391dbe2933eec/LICENSE), Apache-2.0, Copyright 2025 Data Intelligence Lab, The University of Hong Kong. No explicit copyright, SPDX identifier or licensed-under line surfaced in the 39 selected files. Header absence does not resolve origin.
- Preserve applicable author, patent, trademark, attribution and copyright notices. Include Apache terms with redistributions. For any modified file prominently state that the classroom project changed it and record date, source path, commit and changes. Include equivalent records for translated tests and isolated fragments. Preserve MIT for independent local work. Never relicense upstream code as MIT alone.
- No tracked standalone NOTICE identified at this pin. Recheck the chosen subset and dependencies for applicable NOTICE text before import and preserve required attribution in distributed notices. Review [Apache sections 3–6](https://www.apache.org/licenses/LICENSE-2.0) including patent termination and trademark limits.
- Third-party origin unresolved for each item until history, copied fragments, dependencies and tests are checked. [Upstream notices](https://github.com/HKUDS/DeepTutor/blob/37d9d984683e014a17c01751baf391dbe2933eec/THIRD_PARTY_NOTICES.md) cover CSSwitch, Hermes Agent and thinking-orbs. No association with a specific candidate is assumed. Reconcile individual dependency licenses from the [source index](14_SOURCE_EVIDENCE_INDEX.md) before shipping. Fonts, models, weights, examples, voices, animation and artwork require separate review under the [asset policy](../PHASE_5_ASSET_AND_LICENSING_POLICY.md).
- Before approval record evidence of authorship, exact excerpt and diff, license and NOTICE bundle, third-party decision and reviewer. A blank destination means no import proposed. No legal conclusion is implied.

| ID | Path at shared pin | Git blob | Rights | Possible destination |
|---|---|---|---|---|
| S027 | `deeptutor/knowledge/indexing_run.py` | 80b230360cae4228a8e6d10283891eface058cac | P | None |
| S033 | `deeptutor/services/rag/index_versioning.py` | 5afc51126b3edf8e927f586be44cd472fc561e1f | P | None |
| S034 | `deeptutor/services/rag/index_probe.py` | dfa6df64cc71e95a1b08da45809380c774909186 | P | None |
| S035 | `deeptutor/services/rag/pipelines/llamaindex/document_loader.py` | bcc7f11f6c9eb72f1640a18e5de485b9785be48a | P | None |
| S037 | `deeptutor/services/rag/pipelines/llamaindex/retrievers.py` | d2194df9d0018c97692909b8f116ce5452920fc3 | P | apps/api/experiments/retrieval/bm25_adapter.py |
| S045 | `deeptutor/services/rag/source_pages.py` | 0d9f9a60fa0b67c697b485fae831c5854051967b | P | apps/api/classroom/citation_resolver.py |
| S046 | `deeptutor/services/rag/source_visuals.py` | c5e52473029169eb5ddaaa750bb13e6fcfb30b71 | P | apps/api/classroom/figure_labels.py |
| S047 | `deeptutor/services/rag/eval/metrics.py` | 21579c1c04f2cae42ad6ba03058ece3dbc4b6da2 | P | apps/api/experiments/retrieval/rank_metrics.py |
| S048 | `deeptutor/services/rag/eval/matching.py` | cab037804947fbd7b9eb82b197951818e920d3ec | P | apps/api/experiments/retrieval/passage_matching.py |
| S049 | `deeptutor/services/rag/eval/dataset.py` | f22d04c935e9309bed92cb40783d6b7cf00aa4c7 | P | apps/api/experiments/retrieval/dataset.py |
| S050 | `deeptutor/services/rag/eval/runner.py` | 6cf183bcbd52aedabd07afa9ec7b9d6d3306eff8 | P | apps/api/experiments/retrieval/runner.py |
| S051 | `deeptutor/services/rag/eval/report.py` | 02e04b7b8bf36a8c7c31c2a7436118b4d0f6159f | P | apps/api/experiments/retrieval/report.py |
| S052 | `deeptutor/services/rag/eval/diff.py` | 1e6b07cc7f3da18fadea59d90f662bd2ab785885 | P | apps/api/experiments/retrieval/compare.py |
| S065 | `deeptutor/services/memory/consolidator/references.py` | d25191c0ab79735a388ec5beea2067301ae64c96 | P | None |
| S073 | `deeptutor/services/practice/analytics.py` | 438236883fdb29850c90ec64a0c7936556573975 | P | None |
| S078 | `deeptutor/reading/_grounding.py` | fc152bd75dd5554c9539579fa7b97d0e827bc25f | P | apps/api/classroom/selection_ranges.py |
| S079 | `deeptutor/api/routers/reading.py` | ef03c6c550125365c453178a8224fb8cd27c65dc | P | None |
| S083 | `deeptutor/services/notebook/service.py` | 8f007d0ba2f4ec39c1deec0bb88cbaaed14b2832 | P | None |
| S090 | `web/features/chat/transport/TurnRuntimeClient.ts` | 6ac6ec2c761a54456a4bdccf3a3201e786d2bac4 | P | None |
| S093 | `web/components/chat/PersonaPicker.tsx` | d7bf68a2144e4fe848ba7694024467a1ed010c91 | P | apps/web/src/components/workspace/tutor-picker.tsx |
| S094 | `web/components/reading/AnnotationPopover.tsx` | 340549f5780c1aa1e3367b2377f8eb6a512bd457 | P | apps/web/src/components/workspace/selection-actions.tsx |
| S096 | `web/components/reading/workspace/SourceNavigator.tsx` | 488f6a3d968a5d366d130e2ce5a47ef253da3e6f | P | apps/web/src/components/workspace/source-navigator.tsx |
| S097 | `web/components/chat/RagSourceFigures.tsx` | 42b297e8f23c4b891cf996cff670a9741173757f | P | None |
| S098 | `web/components/knowledge/KbIndexFailureBanner.tsx` | 1aad19b58058f278a81a49fe19d6243317d818b2 | P | apps/web/src/components/workspace/processing-failure.tsx |
| S099 | `web/components/knowledge/KbIndexVersionsSection.tsx` | bf6c3a3e8c192865195c5a87ef2ebfc2f81b69b1 | P | None |
| S100 | `web/components/learning/LearningDashboard.tsx` | 523e35cce742f1d3e457ba467add762eb7e823ba | P | None |
| S101 | `web/components/sidebar/SidebarShell.tsx` | e8d5c31bf42b3775a7a109520f9c311e15d75ce6 | P | None |
| S102 | `web/components/notebook/useNotebookSelection.ts` | be2e89017edc72c3ec3847f64e5d4a1e7f6ed0c7 | P | apps/web/src/components/workspace/note-selection.ts |
| S103 | `web/components/space/question-bank/useQuestionBank.ts` | e1e9797858ea16ae4901be1b3e944929135ec7fd | P | apps/web/src/components/workspace/released-question-filter.ts |
| S112 | `web/components/notebook/SaveToNotebookModal.tsx` | 65398b80bdd0e1103a453d664319e5b8b87be979 | P | None |
| S119 | `deeptutor/services/session/turns/context_assembler.py` | cc168612f9cc927d3c1b9bdf5259a4e562562468 | P | None |
| S121 | `web/features/chat/ChatStateAdapter.tsx` | 47dd9633010b15db20826ca3fb26c24e342cc067 | P | None |
| S130 | `tests/services/rag/eval/test_eval_dataset.py` | 68680ff44016a38847366f0cbe751cc8117ea420 | P | apps/api/tests/retrieval/test_eval_dataset.py |
| S131 | `tests/services/rag/eval/test_eval_matching.py` | 79e37be7d677045552c8a764ad4c96e21e3bfad8 | P | apps/api/tests/retrieval/test_eval_matching.py |
| S132 | `tests/services/rag/eval/test_eval_metrics.py` | b22f34c106f15957437afe1ea1bd329b46862141 | P | apps/api/tests/retrieval/test_eval_metrics.py |
| S133 | `tests/services/rag/eval/test_eval_runner.py` | cae645c633bd33178de7cc200e0f5fb02e74f94c | P | apps/api/tests/retrieval/test_eval_runner.py |
| S134 | `tests/services/rag/eval/test_eval_report.py` | ba918a6040a98eda06945f29607ad8ea180b1a85 | P | apps/api/tests/retrieval/test_eval_report.py |
| S135 | `tests/services/rag/eval/test_eval_diff.py` | e7fd538cd7a375a8cda8951e8b1414bc6e4dce2f | P | apps/api/tests/retrieval/test_eval_diff.py |
| S136 | `tests/services/rag/eval/test_search_failure_envelope.py` | 85d6454e7fb39bb6e05281a0ebd103b2cb025487 | P | None |
