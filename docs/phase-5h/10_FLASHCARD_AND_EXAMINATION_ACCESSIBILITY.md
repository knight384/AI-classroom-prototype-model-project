# 10 Flashcard And Examination Accessibility

## H10 learner check

Open Timed mock exams. Select a topic and confirm Standard initially displays 15. Enter 150 and check the range error. Select Adjusted with the keyboard and verify the error clears without losing 150. Escape the confirmation and check focus on Start, then confirm. Verify the heading, paused guidance and continuous clock. Leave, resume and check the original deadline. Separately verify flashcard practice produces no exam attempt.

Repeat at native 200% and 400% zoom, high contrast and reduced motion. Use NVDA with Firefox, VoiceOver with Safari and TalkBack with Chrome on real devices. Confirm option names, limits, errors, dialog description, keyboard return, no tick-by-tick speech, the five-minute, one-minute and thirty-second thresholds and one terminal result. Check OS interruptions, offline resume, touch targets and focus visibility. Record device, browser, AT versions, expected and observed behavior and any failures using synthetic data. These manual checks remain open.

## Historical record before the timing implementation

Preserve recall before reveal, labeled ratings, draft review, saved goals and the distinction between practice and server-timed mocks. mock-exams.tsx explains the continuous 5–90 minute clock. Screen-reader status changes at five minutes, one minute, thirty seconds and deadline checking instead of speaking each tick. Signed verification exercised navigation, confirmation, Escape, resume, sealed answers and results. Long real-time spoken transitions remain unverified.

**Timing adjustment fails the current adjustment route.** [WCAG 2.2.1](https://www.w3.org/TR/WCAG22/#timing-adjustable) requires at least ten times the default for that option. Here 15 minutes requires 150, beyond 90. No turn-off, qualifying extension or justified essential exception established. Learners needing longer may lose work time.

Owner authorized a separate server-enforced accommodation design for later review only. Proposed review scope: offer an accessible pre-start choice through at least 150 minutes for the current default, validate on server, freeze duration and deadline with the attempt, preserve across reload and enforce identically on expiry, retry and receipt replay. Test tampering, cross-account access, clock skew and race with submission. Require owner review before implementation. No timing policy or backend changed. Acceptance remains open.

The [separate timing design](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) expands the earlier outline for owner review. No runtime or eligibility changes.

## Final 5H review · PR 50 baseline

Read-only feasibility check confirmed existing strict minutes validation, persisted setup JSON, absolute timestamp, digest and revision in [mock_exams.py](../../apps/api/classroom/storage/mock_exams.py). Handling time extensions by changing only client controls or the shared schema could break both server authorization and historical digest equality. The [proposed dual reader](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) requires owner approval. No change to standard range, receipts, clock, scores or assistance restrictions.
