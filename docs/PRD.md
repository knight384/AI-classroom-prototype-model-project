# Product requirements

## Goal and audience

A learner studies a short topic, answers a quiz, receives corrective feedback, and sees a relevant missed concept addressed in a later lesson. Initial design assumes a supervised, English-language CBSE Class 9–10 physics pilot and a curated Ohm's law / electric power concept catalog. Use synthetic or authorized adult test accounts while student privacy approvals are pending.

| ID | Origin | Requirement and acceptance |
| --- | --- | --- |
| R1 | PDF | Teacher explains one topic in plain English with an everyday example and an applicable rule. |
| R2 | PDF | Quiz Master produces three MCQs with four distinct choices each. Classmate generates two doubts from the same explanation. Their calls overlap, and Teacher addresses the doubts before the quiz gate. |
| R3 | PDF | The graph waits for learner input and grades all three answers deterministically. Tracker requests one batch of possible explanations for missed questions. |
| R4 | PDF | Earlier mistakes can inform the next Teacher explanation and first quiz question. A first-time learner can complete the same flow with empty memory. |
| R5 | Platform | Sign-in, private lesson history, reload and resume. A second user cannot read or submit another user's lesson. An accepted submission remains available after restart. |
| R6 | Platform | Use up to three unresolved relevant notes and one shared remediation target for the Teacher and Quiz Master. A correct explicit retest suppresses that observation from future recall until new wrong evidence. |
| R7 | Platform | Show score and corrections, distinguish tentative observations, allow memory clear, and explain generation failures and retry availability. |

MVP adaptation changes the concept reviewed and retested. General difficulty adjustment, mastery scoring, and a progress dashboard are future work. The Director, Research, Evaluator and Revision agents, PDF/textbook ingestion and RAG, spaced repetition, real-time classroom, voice, and digital whiteboard are also future work.

Track completion, resume success, content validity, and recurrence of missed concepts during the pilot. Use reviewed items and comparable retests to evaluate learning. Scripted scores and analytics counts alone cannot establish learning impact. Select latency and cost targets after measuring a representative sample in staging. See [Testing](TESTING.md) and [Security](SECURITY.md) for launch gates.
