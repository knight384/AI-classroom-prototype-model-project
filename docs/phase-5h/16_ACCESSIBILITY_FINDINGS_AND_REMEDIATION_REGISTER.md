# 16 Accessibility Findings And Remediation Register

H-F and H-J now have an implemented [adjustment path](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md). Local timing checks passed. Manual H10 acceptance and H-K remain outstanding.

## Historical record before the timing implementation

| Finding | Learner impact | Correction and evidence | Remaining action |
|---|---|---|---|
| H-A | Pinned actions consume reading area | Single scroll, paired captures and keyboard test | Real zoom |
| H-B | Disabled Next can lose position | Refocus first result and announce page | Speech order |
| H-C | Reply arrival hard to discover | Persistent concise status, signed tutor assertion | AT repetition |
| H-D | Updated step hard to locate | Heading focus and described viewport, signed board | Math speech |
| H-E | Old question announced or deadline missed | Post-render legend, timer milestones and dialog description, signed exam | Physical AT |
| H-F | Insufficient timing range | No runtime change authorized | Separate design review, failed timing acceptance |

No assumption of approval to carry H-F as passed. See [exam decision](10_FLASHCARD_AND_EXAMINATION_ACCESSIBILITY.md).

## Final 5H review · PR 50 baseline

| ID | Evidence and remediation | Status |
|---|---|---|
| H-G | A filtered or off-page radio could still be applied. Resolve selection within visible results. | Implemented, Chromium keyboard test |
| H-H | Reset immediately replaced unsaved choices. Added named confirmation, initial Cancel focus, explicit Use defaults and separate Save. | Implemented, signed cancel and confirm checks |
| H-I | WebKit closed the account menu between pressing and clicking Save. Replace blur dismissal with outside interaction checks. | Reproduced, fixed, signed Firefox, WebKit and Chromium verification |
| H-J | Earlier H-F timing range and lack of an approved implementation | Outstanding, see [decision](21_EXAMINATION_TIMING_ACCOMMODATION_DESIGN.md) |
| H-K | Physical AT, large content, forced colors, accessibility tree order and full task equivalents | Manual review remains mandatory |

No finding authorizes deferral of mandatory product corrections to performance work.
