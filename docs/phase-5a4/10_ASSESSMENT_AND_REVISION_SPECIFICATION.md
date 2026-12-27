# 10 · Assessment and revision

## Resolve the goal form first

In [ExamGoals](../../apps/web/src/components/workspace/exam-goals.tsx) preserve required title, date, minutes and existing server validation. While topics load report loading. If unavailable show retry. Explain the need for at least one study day and one reviewed topic before Save goal. Hide empty Priority topics until a topic is selected. Only selected topics may be prioritized. Remove invalid priorities when deselected. Associate guidance with groups and expose a visible status near the action even when disabled. Preserve edits on rejection. Confirm saved only after authoritative success. Test initial state, zero days, zero topics, failed load, edit, deselect last, retry, duplicate activation and reload.

## Distinct evidence

- Practice choices in [Assessment](../../apps/web/src/components/workspace/assessment.tsx) are local before acceptance. Label unsent state. Review, cancel and confirm without duplicate writes. Reconcile uncertain response by lesson ID and receipt. Never expose keys before authorized release through payload, DOM, narration, hints or links.
- Timed mock uses fixed server snapshot and deadline. Show saved count, distinguish pending answers, resume with server time and grade persisted answers on expiry. No pause for character changes. Show deterministic topic results and supported explanations after release only.
- Deck creation retains manual and imported cards, revision conflicts and duplicate handling. Generated cards remain drafts for edit, accept or reject. Revalidate owner and source before acceptance. Preserve source withdrawal and independent manual cards.
- Due queue uses existing FSRS timestamps and local-day projection. Reveal before Again, Hard, Good or Easy. Replay yields one review event. Substantive edits retain history and reset current scheduling under existing rules.
- Planner shows scheduled and missed work, explicit rescheduling and actual completion. Link wrong answers to released evidence. Distinguish tentative misconception, verified mistake and authorized retest resolution. Ratings cannot change classroom mastery. Clear current memory without rewriting history.
