# Lexical adapter fidelity

The [adapter](../../apps/api/experiments/retrieval/benchmark/adapter.py) creates a foreign-key-enabled, in-memory SQLite business engine using the existing Learner and StudyDocument tables. It inserts only generated ready snapshots. Withdrawn records are absent. FastAPI, authentication tokens, upload parsing, queue execution, account admission and generation are outside this harness.

Normalize via TutorQuestion. Check selection cardinality with the actual [StudyRepository.source_pages](../../apps/api/classroom/storage/study.py) before retrieval, matching the condition in [TutorService](../../apps/api/classroom/tutor.py). This matters because a mixed request passed directly to the ranker could still return the allowed subset. A denial here is the adapter applying the tutor rule to real repository filtering. No claim of end-to-end authorization based on it.

Call [retrieve](../../apps/api/classroom/study_retrieval.py) directly. It case-folds Unicode word tokens, counts distinct shared terms, drops zero overlap and sorts by descending overlap then document UUID, page and offset. No custom stop list or synonym expansion. Five documents, 500 question characters, 800-character windows, six results. Record negative ordinal scores to preserve returned order since raw scores are private. All v1 pages are short. Long-window splitting is not evaluated.

Validate returned page slice and extraction version. Preserve native UUID5 and offsets. Add the synthetic page-array digest as E1 revision metadata. Production extraction version alone is not a document revision token. No production version or ownership change. Actual publication fencing is outside the lexical call and covered separately by application regressions.
