# 02 Resource Ownership And Permission Matrix

The frozen 59 paths and 80 operation pairs match 6A. All 75 /v1 operations require a verified active subject. Five health operations have no learner identity. Shared catalog content is still authenticated. Action permission is limited to the operation shown on the self-owned row or parent. No generic administrator, export, restore, download, range or job-cancel capability is implied. Tables show family dependencies, not a claim that every operation joins every table. IDs in braces are path constraints. Inputs name accepted body fields or their discriminated DTO. Query and header names exclude bearer. Outputs are successful schema projections from apps/api/openapi.json.

| Family | Storage / dependencies | Required relationship and worker | Test modules under apps/api/tests |
|---|---|---|---|
| me | learners | subject = id, provision only self | test_auth.py |
| preferences | presentation_preferences | owner, subject scope and revision | test_preferences.py |
| lessons | lessons quizzes questions submissions answers assessments jobs idempotency_records | lesson owner, epoch and gate for writes, prepare/resume jobs | test_classroom_api.py |
| memory | memory_observations retest_targets lessons assessments jobs | owner + epoch, cleanup job on clear | test_jobs.py |
| documents | study_documents study_originals study_upload_commands jobs | owner + document, ready page, document job | test_study_documents.py |
| conversations | tutor_conversations tutor_commands study_documents jobs | owner + conversation + command, live evidence, tutor job | test_study_documents.py, test_tutor_jobs.py |
| decks | flashcard_decks manual_flashcards flashcard_generations flashcard_reviews jobs | owner via deck, card or batch and draft slot, generation job | test_decks.py, test_card_reviews.py, test_flashcard_generation.py |
| exam-goals | examination_goals study_checklists | owner via goal, checklist and task revision | test_planning.py |
| mock-exams | mock_exam_attempts | owner + attempt, answer snapshot and server clock | test_mock_exams.py |
| notes | study_notes note_commands study_documents jobs | owner + note or job, revision and live sources, note job | test_note_jobs.py, test_study_documents.py |
| saved-visuals | saved_visuals study_documents lessons jobs | owner + saved scene, authorized source, visual job | test_saved_visuals.py, test_visual_jobs.py |
| visual-jobs | saved_visuals study_documents lessons jobs | owner + visual job and source | test_visual_jobs.py |
| visuals | reviewed curriculum | shared by eligible learners | test_visuals.py |
| topics | topics concepts topic_concepts | shared by eligible learners | test_classroom_api.py |
| health | operational probes | no learner projection | test_health.py |

| Method and resource | Family | Operation | Body | Parameters | Success projection |
|---|---|---|---|---|---|
| `GET /api/v1/health` | health | Health | — | — | Health (service, status) |
| `GET /health` | health | Health | — | — | Health (service, status) |
| `GET /health/live` | health | Health | — | — | Health (service, status) |
| `GET /health/queue` | health | Queue Health | — | — | Health (service, status) |
| `GET /health/ready` | health | Readiness | — | — | Health (service, status) |
| `GET /v1/lessons` | lessons | History | — | limit, cursor | Page_LessonSummary_ (items, next_cursor) |
| `POST /v1/lessons` | lessons | Create Lesson | CreateLesson (topic_id) | Idempotency-Key | LessonAck (lesson_id, poll_after_seconds, status) |
| `GET /v1/lessons/{id}` | lessons | Lesson | — | — | LessonDetail (action, content, created_at, gate_expires_at, gate_token, lesson_id, poll_after_seconds, reason, retry_allowed, score, stage, status, submission_id, topic_id) |
| `POST /v1/lessons/{id}/retry` | lessons | Retry | — | Idempotency-Key | LessonAck (lesson_id, poll_after_seconds, status) |
| `POST /v1/lessons/{id}/submission` | lessons | Submit | SubmissionBody (answers, gate_token) | Idempotency-Key | SubmissionAck (lesson_id, poll_after_seconds, status, submission_id) |
| `GET /v1/me` | me | Me | — | — | LearnerAccount (learner_id, status) |
| `DELETE /v1/me/memory` | memory | Clear | — | Idempotency-Key | ClearAck (operation_id, poll_after_seconds, status) |
| `GET /v1/me/memory` | memory | Memory | — | limit, cursor | Page_MemoryItem_ (items, next_cursor) |
| `GET /v1/me/memory/operations/{id}` | memory | Cleanup | — | — | CleanupView (operation_id, status) |
| `GET /v1/me/preferences` | preferences | Read Preferences | — | X-Preference-Scope | PreferenceView (revision, settings, unavailable) |
| `POST /v1/me/preferences` | preferences | Save Preferences | PreferenceUpdate (revision, settings) | X-Preference-Scope, Idempotency-Key | PreferenceView (revision, settings, unavailable) |
| `GET /v1/study/conversations` | conversations | Conversations | — | — | list of ConversationSummary (id, title, updated_at) |
| `POST /v1/study/conversations` | conversations | Create | ConversationTitle (title) | — | ConversationSummary (id, title, updated_at) |
| `DELETE /v1/study/conversations/{identifier}` | conversations | Delete | — | — | — |
| `GET /v1/study/conversations/{identifier}` | conversations | Conversation | — | — | ConversationDetail (id, title, turns, updated_at) |
| `POST /v1/study/conversations/{identifier}/title` | conversations | Title | ConversationTitle (title) | — | ConversationSummary (id, title, updated_at) |
| `GET /v1/study/conversations/{identifier}/turn-jobs` | conversations | Pending Turns | — | — | list of TutorJobView (id, state) |
| `POST /v1/study/conversations/{identifier}/turn-jobs` | conversations | Accept Turn | TutorQuestion (documents, guide, mode, question) | Idempotency-Key | TutorJobView (id, state) |
| `GET /v1/study/conversations/{identifier}/turn-jobs/{job}` | conversations | Read Turn Job | — | — | TutorJobView (id, state) |
| `POST /v1/study/conversations/{identifier}/turns` | conversations | Ask | TutorQuestion (documents, guide, mode, question) | Idempotency-Key | ConversationDetail (id, title, turns, updated_at) |
| `GET /v1/study/decks` | decks | List Decks | — | — | list of DeckView (created_at, id, title) |
| `POST /v1/study/decks` | decks | Create Deck | DeckName (title) | Idempotency-Key | DeckView (created_at, id, title) |
| `GET /v1/study/decks/revision` | decks | Revision Snapshot | — | timezone | RevisionSnapshot (decks, estimated_cards, history, recall_estimate, reviewed_today) |
| `DELETE /v1/study/decks/{identifier}` | decks | Delete Deck | — | — | — |
| `GET /v1/study/decks/{identifier}/card-jobs` | decks | List Card Jobs | — | — | list of CardGenerationView (cards, id, source, state) |
| `POST /v1/study/decks/{identifier}/card-jobs` | decks | Generate Deck Cards | CardGenerationRequest (count, source) | Idempotency-Key | CardGenerationView (cards, id, source, state) |
| `POST /v1/study/decks/{identifier}/card-jobs/{job}/drafts/{index}/accept` | decks | Accept Card Draft | CardContent (answer, kind, prompt, version) | — | CardView (content, id, provenance, revision) |
| `POST /v1/study/decks/{identifier}/card-jobs/{job}/drafts/{index}/reject` | decks | Reject Card Draft | — | — | — |
| `GET /v1/study/decks/{identifier}/cards` | decks | List Cards | — | — | list of CardView (content, id, provenance, revision) |
| `POST /v1/study/decks/{identifier}/cards` | decks | Create Card | CardContent (answer, kind, prompt, version) | Idempotency-Key | CardView (content, id, provenance, revision) |
| `POST /v1/study/decks/{identifier}/cards/{card}/edit` | decks | Edit Card | CardChange (content, revision) | — | CardView (content, id, provenance, revision) |
| `POST /v1/study/decks/{identifier}/cards/{card}/remove` | decks | Remove Card | CardRevision (revision) | — | — |
| `POST /v1/study/decks/{identifier}/cards/{card}/review` | decks | Review Deck Card | ReviewCommand (previous_review, rating, revision) | Idempotency-Key | ReviewView (card_revision, due, id, previous_review, rating, reviewed_at, scheduler_version) |
| `GET /v1/study/decks/{identifier}/review-queue` | decks | Card Review Queue | — | timezone | list of ScheduledCard (card, due_day, due_now, review) |
| `POST /v1/study/decks/{identifier}/title` | decks | Rename Deck | DeckName (title) | — | DeckView (created_at, id, title) |
| `GET /v1/study/documents` | documents | Documents | — | — | list of StudyDocumentView (created_at, id, media_type, name, page_count, size_bytes, status) |
| `POST /v1/study/documents` | documents | Upload | binary | X-Document-Name, Idempotency-Key | StudyDocumentView (created_at, id, media_type, name, page_count, size_bytes, status) |
| `DELETE /v1/study/documents/{document}` | documents | Delete | — | — | — |
| `GET /v1/study/documents/{document}/pages/{number}` | documents | Page | — | — | StudyPage (number, text) |
| `GET /v1/study/exam-goals` | exam-goals | List Exam Goals | — | — | list of ExamGoalView (goal, id, revision) |
| `POST /v1/study/exam-goals` | exam-goals | Create Exam Goal | ExamGoalBody (daily_minutes, exam_date, priority_topics, study_days, timezone, title, topics) | Idempotency-Key | ExamGoalView (goal, id, revision) |
| `GET /v1/study/exam-goals/{identifier}/checklist` | exam-goals | Get Study Checklist | — | — | ChecklistResult (checklist) |
| `POST /v1/study/exam-goals/{identifier}/checklist` | exam-goals | Activate Study Checklist | GoalRevision (revision) | — | ChecklistView (checklist_id, goal_revision, revision, tasks, today) |
| `POST /v1/study/exam-goals/{identifier}/checklist/reschedule` | exam-goals | Reschedule Missed | ChecklistChange (checklist_id, revision) | — | ChecklistView (checklist_id, goal_revision, revision, tasks, today) |
| `POST /v1/study/exam-goals/{identifier}/checklist/{task}/complete` | exam-goals | Complete Study Task | CompletionChange (checklist_id, revision, state) | — | ChecklistView (checklist_id, goal_revision, revision, tasks, today) |
| `POST /v1/study/exam-goals/{identifier}/checklist/{task}/move` | exam-goals | Move Study Task | DayChange (checklist_id, day, revision) | — | ChecklistView (checklist_id, goal_revision, revision, tasks, today) |
| `POST /v1/study/exam-goals/{identifier}/edit` | exam-goals | Edit Exam Goal | ExamGoalChange (goal, revision) | — | ExamGoalView (goal, id, revision) |
| `GET /v1/study/exam-goals/{identifier}/plan` | exam-goals | Preview Study Plan | — | — | StudyPlanPreview (available_minutes, days, flashcard_window_days, goal_revision, scheduled_minutes, unscheduled) |
| `POST /v1/study/exam-goals/{identifier}/remove` | exam-goals | Remove Exam Goal | GoalRevision (revision) | — | — |
| `GET /v1/study/mock-exams` | mock-exams | List Mock Exams | — | — | list of MockExamBrief (deadline, id, setup, started_at, status) |
| `POST /v1/study/mock-exams` | mock-exams | Start Mock Exam | MockExamSetup (difficulty, minutes, questions, topics) or StandardExamSetup (difficulty, minutes, mode, policy_version, questions, topics) or AdjustedExamSetup (difficulty, minutes, mode, policy_version, questions, topics) | Idempotency-Key | MockExamView (answers, deadline, id, questions, revision, score, seconds_remaining, setup, started_at, status) |
| `GET /v1/study/mock-exams/timing` | mock-exams | Timing Policy | — | — | TimingPolicy (adjusted_max_minutes, default_minutes, version) |
| `GET /v1/study/mock-exams/{identifier}` | mock-exams | Get Mock Exam | — | — | MockExamView (answers, deadline, id, questions, revision, score, seconds_remaining, setup, started_at, status) |
| `POST /v1/study/mock-exams/{identifier}/answers` | mock-exams | Save Mock Answers | MockAnswerCommand (answers, revision) | — | MockExamView (answers, deadline, id, questions, revision, score, seconds_remaining, setup, started_at, status) |
| `POST /v1/study/mock-exams/{identifier}/submit` | mock-exams | Submit Mock Exam | MockAnswerCommand (answers, revision) | Idempotency-Key | MockExamView (answers, deadline, id, questions, revision, score, seconds_remaining, setup, started_at, status) |
| `GET /v1/study/notes` | notes | Notes | — | — | list of NoteSummary (id, title, withdrawn) |
| `POST /v1/study/notes` | notes | Generate | DocumentNoteSource (documents, focus, kind) or LessonNoteSource (kind, lesson) or TopicNoteSource (kind, topic) | Idempotency-Key | NoteView (generated, id, learner_text, revision, sources, title, withdrawn) |
| `GET /v1/study/notes/generation-jobs` | notes | Pending | — | — | list of TutorJobView (id, state) |
| `POST /v1/study/notes/generation-jobs` | notes | Schedule | DocumentNoteSource (documents, focus, kind) or LessonNoteSource (kind, lesson) or TopicNoteSource (kind, topic) | Idempotency-Key | TutorJobView (id, state) |
| `DELETE /v1/study/notes/generation-jobs/{job}` | notes | Cancel | — | — | — |
| `GET /v1/study/notes/generation-jobs/{job}` | notes | Status | — | — | TutorJobView (id, state) |
| `DELETE /v1/study/notes/{identifier}` | notes | Delete | — | — | — |
| `GET /v1/study/notes/{identifier}` | notes | Note | — | — | NoteView (generated, id, learner_text, revision, sources, title, withdrawn) |
| `POST /v1/study/notes/{identifier}` | notes | Edit | NoteEdit (learner_text, revision, title) | — | NoteView (generated, id, learner_text, revision, sources, title, withdrawn) |
| `GET /v1/study/notes/{identifier}/export` | notes | Export | — | — | NoteExport (text) |
| `GET /v1/study/saved-visuals` | saved-visuals | Saved Scenes | — | — | list of SavedVisualSummary (created_at, id, title, topic_id) |
| `POST /v1/study/saved-visuals` | saved-visuals | Save Scene | SaveReviewedVisual (topic_id) | Idempotency-Key | SavedVisualView (citations, created_at, id, scene, source, title, topic_id) |
| `DELETE /v1/study/saved-visuals/{identifier}` | saved-visuals | Delete Scene | — | — | — |
| `GET /v1/study/saved-visuals/{identifier}` | saved-visuals | Saved Scene | — | — | SavedVisualView (citations, created_at, id, scene, source, title, topic_id) |
| `GET /v1/study/saved-visuals/{identifier}/storyboard` | saved-visuals | Visual Storyboard | — | — | VisualStoryboard (captions_vtt, duration_ms, shots, title, transcript) |
| `GET /v1/study/visual-jobs` | visual-jobs | Pending Visuals | — | — | list of TutorJobView (id, state) |
| `POST /v1/study/visual-jobs` | visual-jobs | Schedule Visual | DocumentNoteSource (documents, focus, kind) or LessonNoteSource (kind, lesson) | Idempotency-Key | TutorJobView (id, state) |
| `GET /v1/study/visual-jobs/{identifier}` | visual-jobs | Visual Status | — | — | TutorJobView (id, state) |
| `GET /v1/study/visuals/{topic_id}` | visuals | Reviewed Scene | — | — | ReviewedVisual (curriculum_version, steps, title, topic_id) |
| `GET /v1/topics` | topics | Topics | — | — | list of TopicView (curriculum_version, description, focus_concepts, id, label) |
