# 01 · Implemented interface at 774bc5d

15 page modules expand to 18 variants. Root layout wraps the app. The workspace route group guards 12 destinations and supplies WorkspaceShell. Account has its own page and authentication handling. Theme uses system, light or dark via classroom-theme cookie and data-theme. The shell groups Learn, Study, Exam preparation and My progress. No separate settings, character roster, reader, whiteboard or results page.

Paths below use apps/web/src/app, components relative to apps/web/src/components and Python handlers relative to apps/api/classroom/http. Classroom reads and commands traverse lib/classroom-api, study-api or tutor-api through api/classroom/[...segments]/route.ts. Backend handlers retain authorization and delegate persistence. Auth actions use the server Supabase client. auth/callback/[purpose]/route.ts handles confirm and recovery, not a page.

| Page file | Component and interaction | Backend boundary |
|---|---|---|
| `(workspace)/classroom/[id]/page.tsx` | lesson-reader, content, assessment, assessment-results · read, submit and retry | classroom.py |
| `(workspace)/classroom/page.tsx` | study-home · find and start a topic | classroom.py |
| `(workspace)/dashboard/page.tsx` | study-home · topics and recent lessons | classroom.py |
| `(workspace)/exams/mock/page.tsx` | mock-exams · save, submit and view results | mock_exams.py |
| `(workspace)/exams/page.tsx` | exam-goals, exam-plan · goals and checklist | exam_goals.py |
| `(workspace)/flashcards/page.tsx` | flashcard-workspace, card-generation, deck-review, revision-summary · decks and FSRS | decks.py |
| `(workspace)/history/page.tsx` | learning-history · practice summary and lessons | classroom.py |
| `(workspace)/memory/page.tsx` | learning-memory · observations and clearing | classroom.py |
| `(workspace)/notes/page.tsx` | notes-workspace · generate, edit and export | notes.py |
| `(workspace)/study/page.tsx` | study-library · upload, inspect pages and delete | study.py |
| `(workspace)/tutor/page.tsx` | tutor-workspace, voice-controls · conversation and citations | tutor.py |
| `(workspace)/visuals/page.tsx` | visual-workspace, visual-generation · step, pan, save and narrate | visuals.py |
| `account/page.tsx` | auth-form, workspace/shell · identity and logout | account.py |
| `auth/[mode]/page.tsx` | auth-shell and auth-form · login, register, forgot, reset | Supabase |
| `page.tsx` | ui/card · connection via lib/backend | main.py |

Workspace components use the workspace/ prefix. Shared states.tsx provides StatusChip, LoadingPanel and ErrorPanel. content.tsx owns AgentPortrait, AgentLabel and LessonText. The lesson renders Teacher explanation, Classmate questions and Teacher replies, Quiz Master assessment and subsequent Tracker feedback. These are role graphics, not selectable characters. Auth feedback uses alert and status. Loading and recovery are in components, with no dedicated app loading.tsx or error.tsx found. Empty states include recent lessons, documents, conversations and saved goals.

globals.css uses system-ui, Tailwind theme mappings, muted slate, red primary, purple AI, success and warning colors, 1rem surface radius, 160ms motion, explicit focus outline, reduced-motion rule and 64rem desktop breakpoint. See [journeys](03_LEARNER_USER_JOURNEYS_AND_INTERACTION_AUDIT.md) for effects and [coverage](02_BROWSER_BASELINE_AND_UI_AUDIT.md) for exercised states.
