# Phase 3L report

## Private deck foundation

Migration 0017 adds private flashcard decks. The signed same-origin gateway exposes create, list, rename and delete. Create commands are idempotent within a learner and reject reuse with a different payload. Creation is serialized through the existing owner-scoped write transaction. Deletion clears the saved title and retains the receipt required to prevent recreation. Each learner can have 20 active decks and 200 creation receipts. All list and mutation queries derive ownership from verified authentication.

The signed test covers invalid access, concurrent create replay, changed-payload rejection, ownership of list and mutations, title changes, deletion and replay after deletion. SQLite deck and migration tests passed three cases with two PostgreSQL variants skipped, exit 0.

This checkpoint exposes the deck API. The learner management UI, card schemas and storage, scheduling, AI generation, study planning, and mock examinations remain pending. The next implementation slice is typed manual cards in owned decks, with private learner-facing deck and card controls.

With disposable PostgreSQL enabled, all five targeted signed deck and migration tests passed in 16.04 seconds (exit 0). The production frontend build including TypeScript and ESLint passed. The focused signed Chromium gateway scenario passed in 15.2 seconds (exit 0) and exercised signed-out rejection, foreign Origin rejection, replay, rename, deletion and replay after deletion.

PR #21 merged the private deck API at 7c98215eb36d66f75764f5334765b72609f21803. Both pre-merge runs passed, and the post-merge run verified 241 backend, 23 standalone Chromium and six integrated scenarios, plus frontend and contract checks. [Foundation run](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47673427302)

## Manual cards and authenticated workspace

Migration 0018 adds manual flashcards with stable identifiers, versioned question, cloze and formula content, server-side limits, revision checks, duplicate detection and receipt-based idempotency. The existing owner transaction serializes card changes and deck removal. Deleting a deck clears dependent card content and retains replay receipts in the same transaction. Cards are plain text, including formula notation.

The signed Flashcards workspace supports deck creation, renaming and deletion, per-deck search, native keyboard answer reveal, and card creation, editing and deletion. It uses the existing project design system after the Astryx registry could not be reached. [Flashcards and scheduler guide](FLASHCARD_SCHEDULER_GUIDE.md)

SQLite and PostgreSQL passed all seven targeted deck, card and migration cases in 81.54 seconds. The initial frontend build caught a missing version field in the generated card contract. The card form now sends version 1 explicitly.

The next implementation slice is durable card generation with owner-scoped review drafts from completed lessons and reviewed topics. Extend it to private documents, notes and misconception evidence with source-deletion fencing. Review scheduling, the revision centre, study plans, mock examinations and Phase 3M remain open. Existing acceptance gates and the one-worker restriction remain open.

The corrected frontend passed ESLint, explicit TypeScript checking and the Next.js production build. The signed deck gateway and mobile card scenarios passed in 57.7 and 51.7 seconds within the wider integration run. The mobile case exercised card creation and reopening after reload, keyboard answer reveal, 390-pixel reflow, search, formula editing, and removal. [Mobile cloze workspace](phase-3l-screenshots/cloze-deck-mobile.png) · [Examination preparation guide](EXAM_PREPARATION_GUIDE.md)

## Full regression status

The current integrated suite completed with six passes and one failure in 6.5 minutes (exit 1). Both deck cases passed. The classroom scenario timed out waiting for the active-account message during its first sign-in. The Windows standalone regression was interrupted after six assessment failures (shell exit 1). The other 17 standalone cases have no result from this run. These results leave local full-browser verification open. The current PostgreSQL-enabled full suite was interrupted before pytest emitted a final count (shell exit 1). The seven targeted backend cases completed successfully before that full run. Original assertions and deadlines were preserved.

Resume full regression using isolated services and run the standalone and integrated exercises sequentially on a responsive host. Use the saved Windows traces to compare sign-in readiness and assessment polling with hosted CI. The earlier hosted PR #21 results apply to its merge baseline.

## Bounded regression investigation at 4950ef1

Both hosted Linux Foundation runs on the identical commit passed 243 backend tests, 23 standalone Chromium tests and seven integrated scenarios. The prior local integrated failure snapshot still showed Sign in. Its trace recorded the login POST taking 5.267 seconds and contained no completed account page request. The standalone traces varied. One recorded successful catalog and lesson creation, then an incomplete account request. Others stopped during sign-in or before a later classroom request. These records locate the missing transitions without establishing a common cause.

The isolated classroom rerun started fresh loopback API and web processes with independent SQLite data and synthetic auth. Health and browser login readiness were checked prior to running. The scenario passed in 35.2 seconds with its original assertions and deadlines (Playwright exit 0). A subsequent wrapper invocation for standalone tests failed to resolve the scratch path after changing directory. Standalone was started separately from the repo root using a fresh fixture-only server and no integration environment. The standalone fixture makes no PostgreSQL queries. This evidence does not identify stale processes, database connectivity, resource contention or Windows as the cause.

[Hosted push run](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47676939322) · [Hosted PR run](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47676954781)

The six interrupted-run assessment cases passed on the isolated Windows fixture rerun in 1.3 minutes, exit 0. It followed the isolated integrated run and preserved deadlines and assertions. This is a focused result and does not replace the earlier interrupted full-scope evidence.

## Durable reviewed-topic and completed-lesson flashcard drafts

Migration 0019 adds owner-scoped generation batches. Commands and jobs are created atomically and use the existing leased worker. Reviewed topics use existing curriculum scenes and completed lessons use the owned lesson explanation. The model receives numbered excerpts and returns bounded typed cards. The server validates evidence numbers against those excerpts and records original source provenance in accepted cards.

Drafts remain separate from the private deck until the learner explicitly accepts them. Learners can edit a draft before accepting or reject it. Review decisions and deduplicated acceptance run under the existing owner transaction and recheck source and deck. The worker rechecks the source, epoch and lease before publishing. Deck deletion invalidates jobs and clears cards. Memory clearing invalidates drafts and removes accepted lesson-derived cards. Manual and accepted reviewed-topic cards remain independent of memory clearing.

Nine targeted SQLite and PostgreSQL cases passed in 24.56 seconds (exit 0), including fenced replacement, replay, cross-owner denial, fabricated evidence and invalidation. The signed completed-lesson lifecycle passed separately on SQLite (one pass, one PostgreSQL variant skipped and two deselected, exit 0). ESLint, standalone TypeScript checking, production build and OpenAPI regeneration passed. Three signed deck browser scenarios passed in 34.2 seconds (exit 0), including mobile generation, refresh, acceptance with editing and rejection with the synthetic provider. [Draft review screenshot](phase-3l-screenshots/draft-review-mobile.png)

Next add private documents with verified passage citations and same-transaction source withdrawal, then note and verified assessment-evidence adapters. The initial review workflow persists decisions and accepts edits with the accept action. Standalone draft-edit persistence and live provider verification remain open.

## Private study-document source adapter

Draft generation now accepts ready, owned study documents and a bounded retrieval focus. It uses the existing deterministic lexical retrieval service. Draft and accepted cards carry a server-derived passage ID, page and offset, with an authorized page link in the workspace. The model can select a supplied excerpt number. Its response cannot set a document ID, page or offset.

Document deletion and expiry use the existing owner transaction to withdraw dependent batches, pending jobs and accepted cards. A new lease cannot revive a withdrawn command. Memory clearing invalidates pending review batches, preserves accepted document-derived cards, and retains the minimum source IDs needed to withdraw those cards later. Independently authored cards remain in the deck after document withdrawal. The UI currently selects one document per request. The service accepts up to five and conservatively withdraws a batch if any selected document disappears.

Seventeen targeted backend cases passed across SQLite and PostgreSQL in 46.14 seconds (exit 0), including real worker generation, fabricated evidence, signed lesson provenance, concurrent source deletion, and preservation of independently authored cards. ESLint, TypeScript, Next.js production build and API contract regeneration passed. All three signed deck scenarios passed in 31.3 seconds (exit 0), including document upload, generation, page citation, explicit acceptance and withdrawal on deletion. The browser used a synthetic generation provider.

Next add owned study notes with note revision and source liveness checks, then the student mistake and tentative misconception sources. The scheduler, revision centre, study plans, timed mocks, Phase 3M and all existing release gates remain open.

### Wider regression

The full signed Chromium integration suite passed all eight scenarios in 1.4 minutes, exit 0. The first complete SQLite and PostgreSQL regression had 245 passes and two Alembic drift failures, exit 1. The metadata declared the generated-card index under a different name than migration 0019. A focused check then caught missing table registration when the application tests ran without importing the worker. The ORM index name now matches the migration, and Alembic explicitly registers the generation table. Isolated drift checks passed on both databases in 6.46 seconds, exit 0.

The complete backend rerun after the Alembic fix passed 247 cases on SQLite and PostgreSQL in 248.98 seconds (exit 0). The complete standalone Windows Chromium suite passed 23 cases in 2.2 minutes (exit 0). These results cover the private document checkpoint and preserve the earlier failed and interrupted evidence.

## Owned study-note source

Flashcard generation can use an owned note at its saved revision. The worker receives bounded note text. Publication and acceptance recheck ownership and revision. Note edits, deletion and withdrawal of a referenced document invalidate related drafts and remove their accepted cards under the same owner transaction. Manually authored cards remain independent.

Eight targeted SQLite and PostgreSQL cases passed in 52.76 seconds, exit 0. Ruff, ESLint, the Next.js production build and API contract generation passed. The updated signed Chromium scenario explicitly exercised note selection, generation, acceptance, note deletion and withdrawal (one passed in 29.0 seconds, exit 0).

Next add verified mistake and tentative misconception source adapters with current memory-epoch validation. FSRS package resolution remains blocked by DNS. The scheduler, revision centre, planner, exams and Phase 3M remain pending.

## Assessment mistakes and tentative misconceptions

The signed deck workflow accepts a completed lesson and incorrect question. It loads the owned persisted assessment and verifies the current memory epoch. The mistake source uses the stored selected and correct answer. The misconception source also requires an unresolved tentative observation tied to the same submission and question. Prompts identify these evidence types separately. Generated content remains a private draft until acceptance and provenance records the original question ID. Memory clearing withdraws affected drafts and accepted cards and leaves hand-authored cards available.

The signed Chromium classroom scenario passed in 40.8 seconds (exit 0) with the synthetic provider, including both evidence types, draft acceptance and rejection, and withdrawal on memory clearing. ESLint and the Next.js production build with TypeScript checks passed. OpenAPI and the frontend contract were regenerated. [Mobile draft review screenshot](phase-3l-screenshots/assessment-source-mobile.png)

PR #22 post-merge Foundation passed on `26fcaf9` with 243 backend tests, 23 standalone Chromium cases, seven integrated cases, frontend verification and API contract verification. [Foundation run 47677579024](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47677579024)

The final targeted run passed 10 cases across SQLite and real PostgreSQL in 51.14 seconds (exit 0). It covered cross-account rejection, correctly answered questions, generation and acceptance replays, manual card preservation, and memory clearing while a generation lease was outstanding. Ruff and git diff checks passed.

## Per-deck FSRS review

Migration 0020 stores append-only review events with versioned FSRS state. The server sets UTC review time and validates both the previous review ID and card revision before rating. It replays an identical command and rejects a changed payload or concurrent second rating. Learner-local dates use IANA time zones. A substantive edit starts a fresh schedule; existing events still identify the previous revision. Card deletion and source withdrawal purge dependent events. Review ratings never update classroom assessment or student memory.

The MIT-licensed FSRS 6.3.4 package installed with `uv sync --locked` after network access was granted. All five deterministic scheduling tests passed (1.62 seconds, exit 0) after correcting an incorrect expected interval in the test fixture. The signed API, flashcard and application run passed 18 cases on SQLite and PostgreSQL (77.82 seconds, exit 0) before review-event erasure was added. The complete backend run includes erasure. The three signed deck scenarios passed (41.3 seconds, exit 0), including a rating and schedule recovery after browser reload. ESLint and production build with TypeScript checking passed. [Mobile review screenshot](phase-3l-screenshots/spaced-review-mobile.png)

Next build the cross-deck revision centre with queue totals, history, weak concepts and lesson recommendations. Examination goals, study planning, mock examinations and Phase 3M remain open.

## Cross-deck revision centre

The private revision endpoint aggregates real schedules across active decks. The browser shows due-now, scheduled-today, overdue, new-card and review-event counts, plus the 20 latest reviews. Historical reviews identify earlier card revisions. Each due deck opens its focused review workflow. The dashboard draws weak concepts from recent unresolved classroom observations and suggests reviewed lessons whose focus concepts match. No mastery or estimated-retention value is displayed in this checkpoint.

The first full signed browser run reported six passes and two failures (exit 1). The new assessment scenario left its deck in the shared synthetic learner's account, so two later deck scenarios could not verify the empty state. The scenario now deletes its own fixture. After the correction, all eight signed Chromium scenarios passed in 1.8 minutes (exit 0). ESLint and the Next.js production build with TypeScript checking passed. [Mobile revision centre](phase-3l-screenshots/revision-centre-mobile.png)

The full scheduler backend run passed 252 cases and failed two migration assertions (483.53 seconds, exit 1). Both failures expected the previous migration revision even though both databases reached 0020. The migration tests now compare the installed revision with the repository head.
The final focused run passed all 12 cases across SQLite and PostgreSQL (35.82 seconds, exit 0), including migration verification, deterministic scheduler cases, private revision totals and previous-revision history.

## Private examination goals

Migration 0021 adds private, versioned examination goals. The authenticated workspace and signed API support reviewed topics, priority topics, a date and IANA time zone, available minutes and study weekdays. Create retries are idempotent, edits and deletion reject stale revisions, and deleted goal payloads are cleared.

The signed API, migration and application run passed 15 tests across SQLite and PostgreSQL (61.11 seconds, exit 0). The integrated mobile goal scenario passed in 15.6 seconds (exit 0), including reload, edit and delete. ESLint, the Next.js production build with TypeScript and API contract generation passed. [Mobile examination goals](phase-3l-screenshots/exam-goals-mobile.png)

## Study planning and saved checklists

Plans use saved goals, current classroom observations, assessment history and upcoming flashcard reviews. The planner respects available study days and minutes and reports unscheduled tasks. Saved checklists support completion, date changes and rescheduling missed tasks. Goal edits and memory clearing withdraw the affected checklist. The signed browser rerun passed after wrapping the empty checklist response in a JSON object that the shared client can read. [Mobile checklist](phase-3l-screenshots/study-checklist-mobile.png)

## Timed mock examinations

Migration 0023 persists private attempts with fixed multiple-choice questions and a server deadline. Saved answers survive refresh. Submission and expiry score the stored snapshot, and the active payload excludes correct options and explanations. Results show time spent, question outcomes and topic scores. The initial bank covers three circuit topics with 12 original items. Independent educational review remains open.

Ruff, ESLint, the production build and API type generation passed. The targeted backend run passed 13 cases on SQLite and PostgreSQL (45.23 seconds, exit 0). The first run failed the PostgreSQL exam case because the new test used the default Windows event loop. The rerun uses the repository database test runner. The signed Chromium case passed (12.7 seconds, exit 0). [Mobile timed exam](phase-3l-screenshots/mock-exam-mobile.png)

All 10 signed Chromium integration scenarios passed at the timed-exam checkpoint (1.6 minutes, exit 0).

## Recall estimate

The revision centre now shows the average FSRS recall estimate for cards with reviews on their current revisions. It names the number of cards included, excludes superseded schedules and leaves the estimate absent until a relevant review exists. Targeted signed API and scheduler verification passed nine cases across SQLite and PostgreSQL (41.56 seconds, exit 0).

## Draft PR #23 browser regression

At `f55dd05`, the push job passed 259 backend tests, 23 standalone Chromium cases, frontend and API contract checks. The integrated suite passed seven scenarios and failed three (exit 1). The pull request job passed the same checks and all 10 integrated scenarios. The push log records a detach on the first matching Reject button. GitHub did not retain a trace artifact for that run. [Push job](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/48711302857/job/149734994564) · [Pull request job](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/48711316717/job/149735039676)

The old UI published the accepted card before removing the accepted draft. Removal depended on the next list response. The test then attempted to reject the first matching draft while that response could remove the match. The job log confirms detachment and the timing gap explains it. Without a hosted trace, the exact request and DOM ordering in that run cannot be established. The two empty-library failures followed the interrupted classroom scenario, which left its Assessment corrections deck under the shared synthetic learner.

The UI removes the exact draft after the server acknowledges a decision and disregards any list response that started before that acknowledgment. The scenario targets batch and draft identifiers and checks stored decisions through the signed gateway. Each integration scenario now has its own signed synthetic learner. Teardown uses a fresh session to remove only decks owned by that scenario, even after interruption.

A controlled Chromium run against the old component (with draft IDs added for observation) held the list response after the accept request returned HTTP 200. The accepted draft stayed visible. Releasing the list response removed that exact element, and a click on the captured Reject button failed with “Element is not attached to the DOM.” The local trace recorded both HTTP 200 responses and the detach. This reproduction failed one scenario (exit 1) as expected. An initial test harness that resumed routing without awaiting the response reported “Route is already handled.” The corrected harness captures and releases the real response and awaits delivery.

The complete signed suite then passed 11 scenarios (exit 0), including the deliberate interruption. That scenario verified that teardown removed the interrupted learner's deck and preserved a different learner's deck.

The corrected classroom scenario passed three independent repetitions with retries disabled (1.8 minutes, exit 0). The three originally affected scenarios also passed sequentially (41.7 seconds, exit 0). Test deadlines and both empty-library checks stayed in place. ESLint, TypeScript, the production build, Ruff lint and format, and regenerated OpenAPI and TypeScript contract comparisons passed.

All 23 standalone Chromium cases passed with a separately managed loopback server (1.4 minutes, exit 0). The initial Windows run reported each case as passed but its managed-server wrapper did not return a process result, so the separately managed run supplies the exit-code evidence.

The full local backend regression passed 259 tests with SQLite and PostgreSQL (584.57 seconds, exit 0). The correction is ready for hosted verification on the draft branch. Phase 3L still has mock-exam mistake review and scoped flashcard import and export open.

## PR #23 merge checkpoint

Local main, origin/main and the development branch met at `2f3f56ca9778881cb31dc0c3a2456c1314b30de0` (divergence 0/0). Both pre-merge workflows passed the draft-decision and isolation correction. The independently verified post-merge Foundation run passed 259 backend tests in 85.20 seconds, 23 standalone Chromium cases in 40 seconds, 11 signed integration scenarios in 1.2 minutes, frontend verification and API contract verification. [Foundation run 48723650878](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/48723650878)

## Closed-attempt mistake review and manual CSV transfer

The results view joins each persisted scoring outcome to its question identifier. Learners can filter for incorrect and unanswered questions, compare their saved choice to the correct answer and explanation, and follow a missed topic into classroom practice. Flashcards and revision remain learner-initiated. Viewing a mock result writes no classroom observation or self-rated review. The original bank has twelve items across three circuit topics and still needs independent educational review.

Manual cards can travel as UTF-8 CSV through an owned deck. CSV parsing is local. All rows and capacity are checked before the first write. Individual saves use the existing signed card command and receipt, so interrupted imports can report partial progress and resume by skipping saved matches. Exports omit identifiers, schedules and generated content subject to source withdrawal. See the [scheduler and transfer guide](FLASHCARD_SCHEDULER_GUIDE.md).

Verification uses the pinned FSRS 6.3.4 environment, synthetic authentication, a simulated educational provider and local databases. The first signed browser run passed 12 of 13 tests (exit 1). The trace showed the new file-selection test sent no card creation request. It injected a file while the selected deck was still loading. The test now waits for the actual import control to be enabled. The first frontend build caught an invalid UTF-8 separator in the new review label. Correcting the source encoding restored the production build.

The broader master brief also describes diagram occlusion cards, optional audio cards, tags, moving cards between decks and questionable-content reporting. These capabilities have no implementation evidence in the current card contract or workspace. CSV supports question, cloze and formula cards. Anki package import and public sharing are outside this transfer implementation.

Final signed integration passed all 13 cases in 2.1 minutes (exit 0, zero skips), including the CSV codec, private CSV transfer, real worker and recorded exam review. Standalone Chromium passed all 23 cases in 1.5 minutes (exit 0, zero skips). Pytest passed all 259 tests on SQLite and disposable PostgreSQL 18.7 in 529.67 seconds (exit 0, zero skips). An earlier run used an absent PostgreSQL role and was interrupted (exit 1, no final count). The successful run initialized a fresh loopback cluster with an explicit test role and shut it down after pytest.

Locked Python sync, Ruff lint and formatting (153 files), backend OpenAPI regeneration, frontend contract comparison, ESLint, TypeScript, production build and static staging topology passed. The database tests exercise Alembic upgrades and metadata drift, duplicate and concurrent reviews, edit resets, source withdrawal, memory epochs, exam deadlines and replay. Automated keyboard and 390-pixel Chromium coverage is narrower than a full accessibility review. [Missed-question review](phase-3l-screenshots/mock-mistake-review-mobile.png) · [CSV transfer](phase-3l-screenshots/csv-transfer-mobile.png)
