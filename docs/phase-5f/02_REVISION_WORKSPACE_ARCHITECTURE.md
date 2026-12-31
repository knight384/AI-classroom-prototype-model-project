# Revision workspace architecture

Keep the existing Next.js shell, same-origin gateway and signed owner context. ExamGoals edits a versioned goal. ExamPlan separates a computed preview from a persisted checklist. FlashcardWorkspace keeps a local deck filter and shortcuts to existing controls. DeckReview submits a rating with card revision and previous event. MockExams renders the returned attempt and never computes the authoritative grade.

No new routes, dependencies, migrations, private caches or inference. Guide and theme selection remain presentation concerns. [Approved assessment specification](../phase-5a4/10_ASSESSMENT_AND_REVISION_SPECIFICATION.md).
