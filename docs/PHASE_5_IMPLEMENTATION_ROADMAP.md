# Phase 5 implementation roadmap

Planning baseline only. Start 5A after the [entry gate](PHASE_5_MASTER_REQUIREMENTS.md). Work in sequence with small reviewable commits. Update the evidence ledger after each slice. A failed safety or data integrity check blocks advancement.

| Slice | Work in order | Deliverable and exit check |
|---|---|---|
| 5A Audit | Enumerate routes, map tasks and capture synthetic baseline before edits. Review accessibility and friction. Compare reference patterns. | Route/state matrix, baseline captures, measurements and ranked backlog linked to findings. Resolve scope gaps before 5B. |
| 5B Identity | Define light/dark semantic tokens for type scale, line length, spacing, surfaces, borders, elevation, focus, feedback and motion. Implement shared buttons, links, fields, dialogs, alerts and skeletons. | Token map and component state sheet with contrast, keyboard and reduced-motion checks. |
| 5C Navigation | Adapt shell, desktop sidebar and mobile navigation. Surface recent lessons, resume, activity and study shortcuts. | Signed-in and empty journeys expose true progress and a clear next action. Verify deep links and history. |
| 5D Classroom | Clarify four agent roles, lesson reading, doubts, replies, visuals, quiz navigation, submission and Tracker feedback. | Signed interrupted lesson, resumed assessment and retest pass. Confirm single acceptance and no leaked answers. |
| 5E Study | Connect document status and preview to tutor citations, note edits, saved diagrams and whiteboard controls. | Verify private sources across sessions, revisions, withdrawal, inaccessible sources and deletion. |
| 5F Revision | Refine deck management, card review, FSRS queue, goals, checklists, practice, timed exams and error review. | Validate due days, duplicate protection, refresh, expiry and authoritative scoring against unchanged contracts. |
| 5G Characters | Give each agent an original portrait, label and readable role. Add interruptible transitions for real processing and speaking. | State map with audio interruption and static variants. Evaluate 3D separately for cost, performance and accessibility before any integration. |
| 5H Accessibility | Audit all slices together across breakpoints, keyboard, touch, screen reader, zoom, contrast and motion. | Resolve blockers and attach manual and automated evidence separately. Independent approval remains DV09. |
| 5I Verification | Compare baseline, optimize measured bottlenecks and run approved regression matrix. Review token drift and contracts. | Phase 5 engineering report, risks and per-gate Phase 4 handback. No release implied. |

## Change control

Keep shared primitives separable from route migrations. For each route, capture before/after, run the affected signed flow, record commit, command, counts, skips and exit, and retain failure evidence. Revert a defective UI slice by reviewed corrective commit without resetting history or changing persisted learner state. Pause for scope review on new backend semantics, paid dependencies, specialist delegation or sensitive data requirements.
