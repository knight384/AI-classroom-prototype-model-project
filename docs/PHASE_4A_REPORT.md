# Phase 4A · Security and recovery evidence

The initial Windows retest used Python 3.12.14 and the original 90-second checkpoint and 15-second extraction deadlines. Run from apps/api with `python -m pytest -q tests/test_checkpoint.py::test_sqlite_restarts_between_start_and_resume "tests/test_study_documents.py::test_private_study_intake[sqlite]" --durations=4`. Two passed, zero failures or skips, 101.82 s, exit 0. Checkpoint test call 42.99 s, document test call 26.53 s plus setup 16.14 s. The document test performs multiple operations. Its total cannot identify an individual subprocess duration. Previous Windows origin remains unresolved. [Historical traces](PHASE_3M_REPORT.md)

## Recovery matrix

| Boundary | Evidence to inspect | Residual risk |
|---|---|---|
| Accepted before claim, retry or expired lease | test_jobs.py, independent database transactions and stale generation checks | External work may execute again |
| Document extraction and deletion before publish | test_study_documents.py, owner and lease validation | Slow subprocess and host stalls |
| Tutor, note and visual generation | test_tutor_jobs.py, test_note_jobs.py and test_visual_jobs.py | Verify every resource against account erasure once policy exists |
| Card generation and memory withdrawal | test_flashcard_generation.py and signed classroom scenario | Separate source deletion from learner-authored content |
| Lost assessment acknowledgment and duplicate attempts | assessment.spec.ts, classroom.spec.ts and test_mock_exams.py | Preserve closed snapshots and score receipts |
| Checkpoint restart and rollback | test_checkpoint.py and test_classroom_workflow.py, fresh thread per case | Multiple graph writers remain unsupported |

For a trusted disposable environment, set CHECKPOINT_WRITER_PYTHON to the absolute previous locked interpreter and use the candidate interpreter to run `-m pytest tests/test_classroom_workflow.py -k classroom_restart` with TEST_POSTGRES_DSN pointing to the disposable cluster. Reverse interpreters to test rollback. Require unchanged lesson identity, three correct answers and zero observations after restart. No business schema change is planned. Backup restoration, account erasure and degraded queue readiness remain open.
