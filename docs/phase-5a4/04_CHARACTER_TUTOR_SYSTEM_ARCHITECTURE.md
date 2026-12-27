# 04 · Character tutor contract

A study guide is a learner-selected teaching style. The role label identifies who performed each educational act. Keep both visible. Default speakers are Nera for Teacher, Tavi for Classmate, Sera for Quiz Master and Ivo for Tracker. Oren, Luma and Kit are alternate starting styles. Every identity may guide study across the full capability matrix below. Switching to Sera for a formula lesson still labels the lesson Teacher.

## Registry and continuity

Use a versioned, closed TypeScript registry beside [content](../../apps/web/src/components/workspace/content.tsx). Each entry has stable ID, display name, approved method, depth, pace, tone, expression keys and licensed local asset key. No prompt, path, URL or executable fields. Validate unique IDs, defaults and text alternatives. Preview in a labelled radio group. Commit on Apply, Cancel discards, reset returns to role defaults. Invalid or removed profile falls back to canonical text. Session-only preference scoped to authenticated account, cleared on sign-out. Reload may return to defaults. Cross-device persistence requires explicit approval.

Keep guide state above view switches and outside graph IDs, command payloads and assessment keys. Preserve lesson, gate, checkpoint, sources, note revisions, unsent component state and receipts. Stop current speech, increment playback generation and ignore stale callbacks. Never restart generation to change a face. Approved future server style controls must be versioned and fingerprinted for replay, bound to the accepted turn and tested for factual parity. No hidden instructions in TutorQuestion.

| Capability for each of seven | Current authority and delivery condition |
|---|---|
| Curriculum teaching and contextual questions | Teacher lesson and Personal Tutor with explicit learner question. Link reviewed topics |
| Notes, uploads and passages | Use authorized ready document turns. Note revision and precise span support require 09 extensions |
| Formulas, calculations and worked examples | Preserve expressions, substitutions, units and conditions. Show only supported steps, ask for missing values |
| Guided practice and revision | Existing validated quiz workflow and FSRS. Classmate can offer a perspective outside live assessment |
| Mistakes and adaptation | Tracker released evidence and current memory epoch. Teacher scaffolds the missed step. Only retest resolves evidence |
| Exam preparation | Goals, rehearsal and released feedback. During an attempt all profiles use identical neutral timing and save cues |

Verify each row for every ID. Retain eight modes in the [mode contract](../PHASE_5_CHARACTER_TUTOR_REQUIREMENTS.md). Personal Tutor, Doubt Solver and Socratic Tutor use explicit questions and reversible scaffolds. Multi-Agent Classroom and Group Discussion use ordered existing contributions. Interactive Whiteboard Tutor uses validated scenes. Revision Partner and Exam Coach respect recall and assessment restrictions. Disable unsupported actions. Additional generated turns require review.
