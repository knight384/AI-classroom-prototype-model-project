# 02 Api Traffic And Resource Classification

## Reading the matrix

Each method inherits its class below and the exact action, parent and allowed fields in [the ownership inventory](../phase-6c/02_RESOURCE_OWNERSHIP_AND_PERMISSION_MATRIX.md). All /v1 operations require verified active identity and relevant ownership, except that reviewed catalog data is shared among active learners. Probe routes are public operational signals. Only invalid identities consume the invalid class. Client-side search over loaded lists has no additional route.

| Class | Cost and legitimate burst | Existing control and candidate dimension | Essential and retry |
|---|---|---|---|
| probe | Low liveness or database readiness, recurring monitors | Existing probe deadlines, restrict at trusted ingress | Operational, bounded monitor backoff |
| session | Provision or resume after sign-in across tabs | Verified subject and eligibility, independent owner lane | Yes, reauthenticate on expiry |
| invalid | Missing or rejected credential, stale tabs | JWT verification, one anonymous rejection lane | No, stop automatic retries |
| read | Lists, pages, search inputs and exports, navigation bursts | Scoped projections and page or resource bounds, owner | Ordinary, manual repeat |
| poll | Document and generation status bursts | Cancellable clients and scoped results, owner | Ordinary, pause on denial |
| write | Edits, reviews, planning, revisions | DTO, version or receipt where available, owner | Ordinary, reconcile before retry |
| upload | Binary intake plus queued extraction | Process slot, quota and receipt, owner and job count | Costly, retain file and original key |
| generate | Lessons, synchronous turns and notes, queued generation | Command, slot or source guard depending on route, owner plus queue for durable work | Costly, check existing command first |
| exam | Exam reads, answers, submissions and assessment | Server deadline and command integrity, owner reserve | Yes, preserve key and deadline |
| receipt | Lesson and cleanup status | Owned state, separate owner lane | Yes, bounded reconciliation |
| withdraw | Remove, cancel, clear and delete | Scoped transaction, separate owner lane | Yes, reconcile outcome |

Opt-in lanes also have a class total and concurrency bound per API process. Caller excess gives 429, shared capacity or unavailable admission gives 503. Existing command and job denials still apply. No automatic retry permission. Classification is deliberately coarse, for example mock exam start shares the bounded exam lane. See 12 for residual contention.

| Method and route | Operation | Class |
|---|---|---|
| `GET /api/v1/health` | Health | probe |
| `GET /health` | Health | probe |
| `GET /health/live` | Health | probe |
| `GET /health/queue` | Queue Health | probe |
| `GET /health/ready` | Readiness | probe |
| `GET /v1/lessons` | History | read |
| `POST /v1/lessons` | Create Lesson | generate |
| `GET /v1/lessons/{id}` | Lesson | receipt |
| `POST /v1/lessons/{id}/retry` | Retry | generate |
| `POST /v1/lessons/{id}/submission` | Submit | exam |
| `GET /v1/me` | Me | session |
| `DELETE /v1/me/memory` | Clear | withdraw |
| `GET /v1/me/memory` | Memory | read |
| `GET /v1/me/memory/operations/{id}` | Cleanup | receipt |
| `GET /v1/me/preferences` | Read Preferences | read |
| `POST /v1/me/preferences` | Save Preferences | write |
| `GET /v1/study/conversations` | Conversations | read |
| `POST /v1/study/conversations` | Create | write |
| `DELETE /v1/study/conversations/{identifier}` | Delete | withdraw |
| `GET /v1/study/conversations/{identifier}` | Conversation | read |
| `POST /v1/study/conversations/{identifier}/title` | Title | write |
| `GET /v1/study/conversations/{identifier}/turn-jobs` | Pending Turns | poll |
| `POST /v1/study/conversations/{identifier}/turn-jobs` | Accept Turn | generate |
| `GET /v1/study/conversations/{identifier}/turn-jobs/{job}` | Read Turn Job | poll |
| `POST /v1/study/conversations/{identifier}/turns` | Ask | generate |
| `GET /v1/study/decks` | List Decks | read |
| `POST /v1/study/decks` | Create Deck | write |
| `GET /v1/study/decks/revision` | Revision Snapshot | read |
| `DELETE /v1/study/decks/{identifier}` | Delete Deck | withdraw |
| `GET /v1/study/decks/{identifier}/card-jobs` | List Card Jobs | poll |
| `POST /v1/study/decks/{identifier}/card-jobs` | Generate Deck Cards | generate |
| `POST /v1/study/decks/{identifier}/card-jobs/{job}/drafts/{index}/accept` | Accept Card Draft | write |
| `POST /v1/study/decks/{identifier}/card-jobs/{job}/drafts/{index}/reject` | Reject Card Draft | write |
| `GET /v1/study/decks/{identifier}/cards` | List Cards | read |
| `POST /v1/study/decks/{identifier}/cards` | Create Card | write |
| `POST /v1/study/decks/{identifier}/cards/{card}/edit` | Edit Card | write |
| `POST /v1/study/decks/{identifier}/cards/{card}/remove` | Remove Card | withdraw |
| `POST /v1/study/decks/{identifier}/cards/{card}/review` | Review Deck Card | write |
| `GET /v1/study/decks/{identifier}/review-queue` | Card Review Queue | read |
| `POST /v1/study/decks/{identifier}/title` | Rename Deck | write |
| `GET /v1/study/documents` | Documents | poll |
| `POST /v1/study/documents` | Upload | upload |
| `DELETE /v1/study/documents/{document}` | Delete | withdraw |
| `GET /v1/study/documents/{document}/pages/{number}` | Page | read |
| `GET /v1/study/exam-goals` | List Exam Goals | read |
| `POST /v1/study/exam-goals` | Create Exam Goal | write |
| `GET /v1/study/exam-goals/{identifier}/checklist` | Get Study Checklist | read |
| `POST /v1/study/exam-goals/{identifier}/checklist` | Activate Study Checklist | write |
| `POST /v1/study/exam-goals/{identifier}/checklist/reschedule` | Reschedule Missed | write |
| `POST /v1/study/exam-goals/{identifier}/checklist/{task}/complete` | Complete Study Task | write |
| `POST /v1/study/exam-goals/{identifier}/checklist/{task}/move` | Move Study Task | write |
| `POST /v1/study/exam-goals/{identifier}/edit` | Edit Exam Goal | write |
| `GET /v1/study/exam-goals/{identifier}/plan` | Preview Study Plan | read |
| `POST /v1/study/exam-goals/{identifier}/remove` | Remove Exam Goal | withdraw |
| `GET /v1/study/mock-exams` | List Mock Exams | exam |
| `POST /v1/study/mock-exams` | Start Mock Exam | exam |
| `GET /v1/study/mock-exams/timing` | Timing Policy | exam |
| `GET /v1/study/mock-exams/{identifier}` | Get Mock Exam | exam |
| `POST /v1/study/mock-exams/{identifier}/answers` | Save Mock Answers | exam |
| `POST /v1/study/mock-exams/{identifier}/submit` | Submit Mock Exam | exam |
| `GET /v1/study/notes` | Notes | read |
| `POST /v1/study/notes` | Generate | generate |
| `GET /v1/study/notes/generation-jobs` | Pending | poll |
| `POST /v1/study/notes/generation-jobs` | Schedule | generate |
| `DELETE /v1/study/notes/generation-jobs/{job}` | Cancel | withdraw |
| `GET /v1/study/notes/generation-jobs/{job}` | Status | poll |
| `DELETE /v1/study/notes/{identifier}` | Delete | withdraw |
| `GET /v1/study/notes/{identifier}` | Note | read |
| `POST /v1/study/notes/{identifier}` | Edit | write |
| `GET /v1/study/notes/{identifier}/export` | Export | read |
| `GET /v1/study/saved-visuals` | Saved Scenes | read |
| `POST /v1/study/saved-visuals` | Save Scene | write |
| `DELETE /v1/study/saved-visuals/{identifier}` | Delete Scene | withdraw |
| `GET /v1/study/saved-visuals/{identifier}` | Saved Scene | read |
| `GET /v1/study/saved-visuals/{identifier}/storyboard` | Visual Storyboard | read |
| `GET /v1/study/visual-jobs` | Pending Visuals | poll |
| `POST /v1/study/visual-jobs` | Schedule Visual | generate |
| `GET /v1/study/visual-jobs/{identifier}` | Visual Status | poll |
| `GET /v1/study/visuals/{topic_id}` | Reviewed Scene | read |
| `GET /v1/topics` | Topics | read |

## Outside FastAPI

| Flow | Identity and permission | Cost and use | Control, failure and retry |
|---|---|---|---|
| Login | Anonymous, origin and valid form | High, classroom sign-in wave | Provider and proposed network plus surrogate, generic error, deliberate retry |
| Register | Anonymous, signup enabled | High, onboarding | Provider and separate budget, generic acknowledgement or unavailable |
| Password recovery | Anonymous email then separate recovery session | Mail, occasional burst | Separate reserve, generic response, bounded resend |
| Callback and refresh | Provider code or valid cookie generation | Multi-tab redirects | Provider and generation checks, terminate loops, resume via sign-in |
| Logout | Current session and origin | Essential, cross-tab | Local invalidation independent of study limits, verify provider separately |
| Processing, claim and renewal | Internal worker with lease | Sustained CPU or provider work | Queue, backoff and heartbeat independent of HTTP, fence stale publication |
