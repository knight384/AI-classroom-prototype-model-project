# 06 · Educational capabilities and gaps

[Source IDs](12_SOURCE_EVIDENCE_INDEX.md) locate candidate code. Low coupling means isolated calculation or presentation. Medium requires an adapter. High means a runtime, model or data boundary. These are research options under the current [Phase 5 scope](../PHASE_5_MASTER_REQUIREMENTS.md).

| Capability and upstream path | Classroom equivalent and gap | Dependency and coupling | Proposed action and required check |
|---|---|---|---|
| Personal tutoring S012, S053 | Private tutor, no approved style registry yet | Agent loop and profile files, high | Adapt scaffolding. Check identical supported facts across profiles. |
| Question answering S032, S045 | Cited page answers, limited semantic matching | Retrieval adapters, medium | Evaluate ranking before broadening. Require evidence or abstention. |
| Deep problem solving S067 | Worked explanations, no general solve loop | Solve session and tools, high | Study decomposition. Verify arithmetic independently and block in-exam solution requests. |
| Socratic guidance S053, S068 | Teacher and follow-up questions, no explicit progressive hint mode | Prompt conventions, medium | Use bounded hint steps with opt-out. Teacher preset and EduHub skill text alone do not establish enforcement. |
| Mastery Path S068–069, S109 | Adaptive retesting and planning, no equivalent topic map | Mastery service and progress, high | Explore evidence-linked prerequisites. Verify cold start and separate recall from grading. |
| Immersive Reading S077–080, S114 | Extracted page preview, no continuous anchored reading experience | Material store and reader layout, high | Prototype navigation only after approval. Reopen the exact authorized page after rotation. |
| Interactive Books S081–082 | Lessons and saved notes, no compiled book | Compiler, blocks and progress, high | Defer book generation. Typed chapters only, reject executable blocks. |
| Learning notebook S083, S102, S112 | Editable learner notes with generated sections, limited cross-surface capture | Notebook record schema, medium | Study source-linked saves. Test duplicate action and withdrawn excerpt removal. |
| Question Bank S075, S103 | Classroom snapshots and mock attempts, limited reuse across attempts | Practice storage and tool access, high | Propose filtered previously released questions. Test no access to hidden keys. |
| Practice S074, S073 | Reviews, quizzes, timed mock exams | PracticeStore writes and analytics, high | Study untimed retry workflow. Test concurrent submissions and practice isolation. |
| Mistakes S073–074 | Verified incorrect responses and tentative inference | First-wrong history, medium | Add evidence navigation proposal. Preserve historical errors after successful retest. |
| Spaced repetition S071–072 | FSRS 6.3.4 | Different interval state, high | Reject replacement. Test due day across timezone transitions. |
| Progress S069, S082, S111 | History, observed weakness and revision counts | Journal and mastery aggregation, high | Display denominators and last evidence. Never infer progress from page visits alone. |
| Planning S076, S113 | Goal previews, checklists and rescheduling | Calendar endpoints and tasks, medium | Explore day grouping. Test overdue tasks without duplicate reassignment. No parity claim for automatic planning. |
| Interactive visuals S084 | Saved validated scenes and text alternatives | Generation and code review pipeline, high | Keep scene allowlist. Reject scripts even after automated review. |
| Mathematics S070, S085, S105 | Deterministic scoring, limited rich notation | Math renderer and optional Manim, high | Evaluate accessible formula text separately. No subprocess renderer. Check malformed expressions. |
| Source annotations S079, S094 | Page citations, no general stored highlights | Annotation store and selection UI, medium | Propose revision-bound anchors. Test withdrawal and stale offsets. |
| Selected-text explanation S078, S110 | Question plus selected documents, no trusted span field | Range helper low, Markdown mapping medium | Investigate disambiguation. Test repeated sentences, Unicode and markup transformations. |
| Voice S086–087 | Browser-local recognition, confirmed transcript and narration | Provider adapters, high | Reuse cancellation concepts only. No external audio transmission. Keep physical DV06 open. |

## Representative learning loops

ReadingWorkspace coordinates the reader, AnnotationPopover offers actions and the reading router handles annotations. The grounding helper finds a literal selection first, then normalized text with an index map. A repeated phrase can resolve to the first occurrence. Preserve explicit page and offset, recheck text and ask the learner when ambiguous. A modeled educational action does not establish a verified end-to-end annotation-to-chat flow.

For practice, deeptutor/api/routers/practice.py exposes a review handler around 167. PracticeStore.review, the daily scheduler and analytics separate response recording from historical summaries. Compare that separation to our [card reviews](../../apps/api/classroom/storage/card_reviews.py), [planner](../../apps/api/classroom/storage/planning.py) and [timed attempts](../../apps/api/classroom/storage/mock_exams.py). Reuse the navigation idea while leaving command semantics intact.
