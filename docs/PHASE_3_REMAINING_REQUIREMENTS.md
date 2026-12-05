# Remaining Phase 3 Implementation Requirements

Continue the Multi-Agent Adaptive AI Learning Platform from the current implementation checkpoint.

Branch:

feature/phase-3-completion

Latest reported local commit:

ab44a26

The working tree is clean.

The existing authorization covers Phase 3I through Phase 3M. No further individual milestone authorization is required.

Save this entire brief as:

docs/PHASE_3_REMAINING_REQUIREMENTS.md

This is the authoritative continuation brief for the remaining work. It supplies the missing later-milestone acceptance criteria without requiring retrieval of earlier conversations.

Preserve the existing PHASE_3_MASTER_BRIEF.md and its historical availability notes. Do not misrepresent this continuation brief as a verbatim recovery of the original document.

# 1. Current checkpoint

Implemented Phase 3I functionality:

- Private document ingestion.
- Plain-text and PDF extraction.
- Owner-scoped document library.
- Document deduplication.
- Authorized page previews.
- Deterministic lexical retrieval.
- Private conversational tutor.
- Source-grounded citations.
- Ask Anything frontend.
- Private AI study notes.
- Learner-authored note annotations.
- Plain-text note export.
- Source-dependent answer and note withdrawal.
- Preservation of independent learner-authored text.

The generated study-note sections are read-only. Preserve provenance and distinguish this implementation from unrestricted editing of generated content.

Latest reported verification:

- Eight targeted backend tests passed on SQLite and real PostgreSQL.
- Four integrated Chromium scenarios reported passing, but the Windows runner did not produce a final teardown summary.
- Twenty-two of twenty-three Chromium regression cases passed in one run.
- The remaining memory scenario timed out during sign-in and passed on a focused rerun under its original deadline.
- Ruff, ESLint, TypeScript, production build, API contracts, static staging topology and publication scans passed.

Do not claim a clean complete regression run for this checkpoint.

The cause of the Windows sign-in timeout and earlier host stalls remains unconfirmed.

Read:

- AGENTS.md.
- docs/PHASE_3_EXECUTION_STATUS.md.
- docs/PHASE_3_MASTER_BRIEF.md.
- docs/PHASE_3I_REPORT.md.
- docs/DOCUMENT_INTELLIGENCE_GUIDE.md.
- Existing architecture, security, database, API and testing documentation.

Inspect actual source code and Git history.

Do not repeat completed implementation.

# 2. Finish Phase 3I — Durable document processing

## 2.1 Persisted document lifecycle

Replace the ready-only document intake model with a durable processing lifecycle.

Support appropriate states, such as:

- Queued.
- Processing.
- Ready.
- Failed.
- Deleting or deleted, where required by the lifecycle.

Choose names consistent with the existing application contracts.

Persist sufficient information to recover interrupted work.

An accepted upload must not disappear because the API process exits before extraction finishes.

Preserve:

- Verified learner ownership.
- File-size limits.
- File-signature validation.
- Per-learner deduplication.
- Private original content.
- Bounded extraction.
- Stable page references.

## 2.2 Durable scheduling

Reuse the existing database-backed job queue.

Implement atomic document acceptance and processing-job scheduling.

Use:

- Durable job identifiers.
- Owner binding.
- Document binding.
- Idempotency records.
- Renewable leases.
- Fencing generations.
- Bounded retries.
- Normalized failure states.

Do not introduce an unrelated queue framework.

Never hold a database transaction open while parsing files or calling an external provider.

## 2.3 Worker processing

Integrate document extraction into the existing worker architecture.

Preserve the mandatory one-graph-worker-per-database restriction.

Ensure document-processing operations do not indefinitely block classroom execution.

Use appropriately bounded subprocesses for file extraction.

Enforce:

- Processing deadlines.
- File-size limits.
- Page-count limits.
- Extracted-text limits.
- Memory limits where practical.
- Temporary-file cleanup.
- Bounded concurrency.

Distinguish temporary failures from permanent unsupported-file failures.

## 2.4 Restart recovery

Test interruption:

- After accepting an upload.
- Before claiming its processing job.
- During extraction.
- After extraction but before publication.
- After durable publication but before job completion.
- During document deletion.

Recover using authoritative persisted state.

Do not duplicate extracted passages or logical processing jobs.

Do not claim exactly-once external execution.

## 2.5 Deletion and stale-job fencing

Ensure a deleted document cannot be recreated by:

- A delayed extraction worker.
- An expired lease holder.
- A repeated upload-processing command.
- A pending tutor-generation operation.
- A pending study-note generation operation.

Use appropriate resource generations, tombstones or equivalent durable invalidation mechanisms.

Recheck ownership, resource existence and fencing state before publishing results.

Deleting a source must prevent future retrieval and withdraw affected derived content according to the existing documented semantics.

Preserve independent learner-authored writing.

Test concurrent deletion and publication using independent database sessions.

## 2.6 Processing frontend

Update the authenticated study library to display actual persisted processing states.

Support:

- Upload acknowledgment.
- Queued and processing status.
- Ready documents.
- Safe failure messages.
- Supported retry actions.
- Deletion during processing.
- Polling cancellation.
- Refresh recovery.

Do not display fabricated processing percentages.

Do not expose extracted page previews before the document is ready.

## 2.7 Durable tutor and note generation

Review existing synchronous tutor and study-note generation.

Implement durable generation jobs for expensive operations where required by the existing brief.

Preserve:

- Conversation history.
- Command idempotency.
- Source references.
- Ownership.
- Source revalidation.
- Note revision checks.
- Deletion invalidation.

If retaining a bounded synchronous interaction for responsiveness, document the actual execution guarantees and justify the architectural boundary.

Do not claim restart recovery for synchronous operations that do not provide it.

## 2.8 Private storage abstraction

Implement an appropriate private storage interface.

Support a secure local-development adapter and a compatible production storage boundary.

Existing database-backed storage may remain an adapter where justified.

Prevent:

- Public file exposure.
- Cross-owner reads.
- Arbitrary storage paths.
- Path traversal.
- Orphaned files after interrupted operations.

Do not create external storage accounts or incur unauthorized costs.

## 2.9 Additional document formats

Extend the existing plain-text and PDF support where safely feasible to:

- DOCX.
- PPTX.
- JPEG.
- PNG.

Preserve page, slide or image references.

Use bounded and pinned extraction libraries.

Reject malformed archives, decompression bombs and unsupported encrypted content.

Never execute embedded scripts or macros.

Image extraction and handwritten-note interpretation must clearly communicate uncertainty.

If a required OCR or vision provider is unavailable, document the precise configuration or verification blocker.

Do not claim unsupported extraction functionality.

## 2.10 Retention and quotas

Implement documented configurable retention and resource limits.

Cover:

- Original uploads.
- Extracted text.
- Conversations.
- Generated notes.
- Pending generation jobs.
- Temporary processing files.
- Deleted-resource tombstones.

Apply owner-scoped upload and generation limits.

Prevent unbounded storage and job growth.

Do not promise deletion from external providers or backups unless verified.

## 2.11 Complete Phase 3I verification

Run applicable tests for:

- Authenticated uploads.
- Owner-scoped deduplication.
- Document-processing lifecycle.
- Durable job scheduling.
- Worker restart recovery.
- Lease expiration.
- Stale-worker publication rejection.
- Concurrent deletion.
- Cross-account isolation.
- Invalid file signatures.
- Oversized files.
- Malformed documents.
- Archive extraction limits.
- Stable source references.
- Source-grounded tutoring.
- Study-note generation.
- Note revision conflicts.
- Source deletion and citation withdrawal.
- Plain-text export.
- Provider failures.
- Storage cleanup.
- Retention behavior.
- Browser processing states.

Run the complete backend regression suite on SQLite and real PostgreSQL.

Run the complete Chromium regression suite and integrated scenarios.

Investigate the Windows Playwright teardown problem and sign-in timeout.

Preserve original assertion deadlines unless a documented technical reason justifies modification.

Do not treat individual test success messages as proof of a successful complete process exit.

Record exact results and exit status.

Update:

docs/PHASE_3I_REPORT.md

docs/DOCUMENT_INTELLIGENCE_GUIDE.md

docs/PHASE_3_EXECUTION_STATUS.md

Capture actual screenshots.

Use separate reviewable commits for coherent implementation slices.

Do not mark Phase 3I fully verified until applicable requirements pass or remaining blockers are explicitly recorded.

# 3. Phase 3J — Complete visual learning requirements

Use the recovered existing Phase 3J requirements together with this complete milestone specification.

## 3.1 Structured visual explanations

Implement typed, validated visual-scene specifications.

Support:

- Educational text.
- Mathematical equations.
- Coordinate graphs.
- Flowcharts.
- Timelines.
- Physics diagrams.
- Circuit illustrations.
- Geometric diagrams.

Generate scenes from existing Teacher explanations, reviewed topics and authorized source material.

Use deterministic rendering components.

Enforce maximum scene complexity.

Do not execute arbitrary AI-generated Python, HTML, JavaScript, SVG or shell commands.

## 3.2 Interactive whiteboard

Implement a responsive educational whiteboard.

Support:

- Step-by-step explanations.
- Previous and next steps.
- Zoom and pan.
- Formula rendering.
- Graph visualization.
- Safe annotations where supported.
- Saved visual resources.
- Accessible text alternatives.

Use the existing design system.

Preserve source references and resource ownership.

## 3.3 Educational video pipeline

Implement:

Teacher explanation
→ validated storyboard
→ structured scenes
→ deterministic animation
→ optional narration
→ captions and transcript
→ video composition
→ private educational resource.

Use durable background jobs.

Evaluate Remotion, FFmpeg and controlled Manim templates.

Choose the simplest suitable implementation.

Do not require every candidate dependency.

Do not use unrestricted text-to-video generation as a mandatory dependency.

## 3.4 Video interface

Implement:

- Private video library.
- Video-generation requests.
- Actual processing states.
- Authorized playback.
- Playback controls.
- Captions.
- Transcript.
- Lesson associations.
- Safe regeneration controls.
- Resource deletion.

Distinguish silent educational animations from narrated videos.

Do not display fake generated videos.

## 3.5 Processing and security limits

Enforce:

- Maximum video duration.
- Maximum scene count.
- Rendering deadlines.
- Output-size limits.
- Storage quotas.
- Concurrent rendering limits.
- Provider budgets.
- Safe temporary-file cleanup.

Isolate media processing.

Prevent arbitrary code execution and unsafe file access.

Ensure expensive rendering cannot indefinitely block classroom jobs.

## 3.6 Verification and acceptance

Verify:

- Scene schema validation.
- Invalid scene rejection.
- Mathematical rendering.
- Coordinate graphs.
- Educational diagrams.
- Animation rendering.
- Playback.
- Captions.
- Resource authorization.
- Job interruption and recovery.
- Rendering failure.
- Resource deletion.
- Stale-worker invalidation.
- Processing limits.
- Unsafe input rejection.

Generate at least one real deterministic educational animation using synthetic physics content when local rendering tools are available.

Distinguish actual rendering from simulated-provider verification.

If narration or an external provider is unavailable, record that limitation.

Do not report full live AI video generation unless the actual pipeline was executed.

Capture actual whiteboard, processing-status and video-player screenshots.

Create:

docs/PHASE_3J_REPORT.md

docs/VISUAL_LEARNING_GUIDE.md

Suggested milestone commit:

feat: implement structured visual learning and educational video generation

Update the execution tracker and continue to Phase 3K.

# 4. Phase 3K — Voice learning, educational podcasts and AI characters

## 4.1 Original agent character identities

Develop distinct original representations for:

Teacher:
Professional, approachable and educational.

Classmate:
Curious and encouraging.

Quiz Master:
Focused and organized.

Tracker:
Analytical and constructive.

Support:

- Original or appropriately licensed artwork.
- Distinct role labels.
- Appropriate expressions.
- Accessible descriptions.
- Optional character customization.
- Reduced-motion alternatives.

Original anime-inspired designs are acceptable.

Do not copy recognizable existing anime characters or proprietary assets.

If finished artwork cannot be supplied, retain original simple vector representations or role icons.

Do not falsely claim placeholder artwork is finished character design.

Keep character presentation separate from authoritative grading and evidence policies.

## 4.2 Character animation

Implement restrained animation states:

- Idle.
- Speaking.
- Listening.
- Actual processing.
- Completed.

Drive speaking animations from actual audio playback.

Drive processing indicators from actual supported server state.

Do not fabricate live agent events.

Prefer lightweight CSS or safe SVG animation.

Respect reduced-motion preferences.

## 4.3 Text-to-speech provider abstraction

Implement a provider-neutral narration interface.

Support:

- Validated narration requests.
- Configurable approved voices.
- Voice metadata.
- Request deadlines.
- Usage accounting.
- Validated audio outputs.
- Normalized errors.
- Resource ownership.
- Audio storage and cleanup.

Implement actual supported adapters where justified.

Use existing provider and configuration conventions.

Do not automatically purchase services.

Do not commit API keys.

Do not use synthetic test audio as a production provider.

## 4.4 Voice tutoring

Where supported, implement:

- Explicit microphone permission.
- Recording start.
- Recording stop.
- Recording cancellation.
- Speech transcription.
- Transcript editing.
- Confirmation before sending a question.
- Tutor responses.
- Spoken tutor responses.
- Playback controls.
- Accessible transcripts.
- Text-only fallback.

Never activate microphones automatically.

Clearly describe whether processing is local, browser-provided or external.

Minimize raw audio retention.

Handle unsupported browsers and denied permissions.

Do not claim offline transcription if audio is processed remotely.

## 4.5 Educational podcasts

Implement educational podcasts based on:

- Reviewed curriculum topics.
- Completed lessons.
- Authorized uploaded documents.

Use Teacher and Classmate roles for structured two-speaker conversations.

Support:

- Validated scripts.
- Speaker labels.
- Educational explanations.
- Worked examples.
- Common misconceptions.
- Formula summaries.
- Revision questions.
- Source references.
- Optional narration.
- Audio composition.
- Durable generation.
- Private playback.
- Transcripts.
- Playback speed.
- Seeking.
- Resource deletion.

Do not impersonate real individuals or clone recognizable voices without authorization.

Preserve educational accuracy and source provenance.

## 4.6 Frontend experience

Implement:

- Educational podcast library.
- Podcast transcript and detail page.
- Accessible audio player.
- Voice input controls.
- Recording and transcription states.
- Character presentation.
- Honest provider-configuration states.

Reuse the existing light and dark design system.

Provide responsive layouts.

Do not present unavailable audio capabilities as operational.

## 4.7 Verification

Test:

- Microphone permission.
- Recording cancellation.
- Unsupported features.
- Transcription failure.
- Playback.
- Text fallback.
- Voice provider configuration.
- Provider failure.
- Script validation.
- Podcast ownership.
- Source deletion.
- Podcast deletion.
- Safe transcript rendering.
- Background-job recovery.
- Resource limits.
- Reduced motion.

Capture actual screenshots.

Distinguish independent component tests from live voice and podcast generation.

Create:

docs/PHASE_3K_REPORT.md

docs/VOICE_AND_AUDIO_GUIDE.md

Suggested milestone commit:

feat: implement voice learning educational podcasts and agent characters

Update the execution tracker and continue to Phase 3L.

# 5. Phase 3L — Intelligent revision and examination preparation

Implement the previously authorized Retain-inspired revision system.

Divide this milestone into smaller reviewable implementation slices.

Preserve the existing three-question classroom assessment contract.

## 5.1 Flashcard generation

Generate flashcards from:

- Completed lessons.
- Incorrect assessment answers.
- Tentative misconception observations.
- Study notes.
- Uploaded documents.
- Reviewed curriculum concepts.

Use validated structured outputs.

Retain concept associations and source references.

Provide bounded card-count and generation-depth settings.

Mark AI-generated cards as editable learning resources.

Do not claim independent educational verification unless it occurred.

## 5.2 Deck management

Implement private flashcard libraries.

Support:

- Deck creation.
- Deck renaming.
- Deck deletion.
- Subdecks where justified.
- Card creation.
- Card editing.
- Card deletion.
- Moving cards between decks.
- Tags.
- Search and filtering.
- Duplicate detection.
- Due-card counts.
- Review history.
- Source references.

Provide a misconception-based revision collection.

Preserve owner-scoped access.

Define how memory clearing affects derived flashcards.

Do not allow stale jobs to recreate cleared misconception content.

## 5.3 Advanced flashcard types

Support:

- Question-and-answer cards.
- Cloze deletion cards.
- Formula-based cards.
- Image occlusion cards.
- Audio cards when Phase 3K supports audio.

Use typed and versioned card schemas.

Provide accessible answer-reveal interactions.

Use structured image overlay regions for image occlusion.

Do not execute imported card templates, scripts or generated code.

Ensure formulas remain non-executable.

## 5.4 Review and editing

Allow learners to:

- Review generated cards.
- Inspect source passages.
- Correct inaccurate content.
- Accept or discard generated cards.
- Remove duplicates.
- Report questionable content.

Document how substantive edits affect previous scheduling state.

Do not silently preserve misleading retention estimates after major card changes.

## 5.5 Deterministic spaced repetition

Evaluate FSRS or another established, appropriately licensed algorithm.

Pin the selected library version.

Implement a deterministic scheduler.

Store:

- Stable card identifiers.
- Review events.
- Review timestamps.
- Review ratings.
- Scheduling state.
- Next review date.
- Difficulty estimates where supported.
- Stability estimates where supported.
- Scheduler version.

Support ratings:

- Again.
- Hard.
- Good.
- Easy.

Use UTC persistence and timezone-aware scheduling.

Do not ask Gemini to invent review intervals.

Ensure idempotent review submissions.

Handle concurrent and duplicate reviews.

Support deterministic reconstruction where appropriate.

Test version changes and card-edit effects.

Keep self-reported recall distinct from assessment evidence.

Do not automatically resolve misconceptions based on flashcard self-ratings.

## 5.6 Smart Revision workspace

Implement a daily revision centre.

Show actual:

- Cards due today.
- New cards.
- Overdue cards.
- Review history.
- Review session progress.
- Relevant weak concepts.
- Evidence-supported remedial lesson recommendations.

Implement focused flashcard review sessions.

Do not fabricate recall or mastery percentages.

## 5.7 Exam goals

Allow learners to define:

- Exam title.
- Exam date.
- Reviewed curriculum topics.
- Available daily study time.
- Preferred study days.
- Learning priorities.

Support editing and deletion.

Validate dates and workload.

Do not claim reviewed support for complete CBSE, JEE, NEET or university syllabuses unless those curricula have actually been reviewed.

## 5.8 Personalized study planner

Implement a deterministic planning service considering:

- Examination deadline.
- Daily available study time.
- Remaining curriculum topics.
- Estimated workload.
- Scheduled flashcard reviews.
- Assessment evidence.
- Relevant unresolved observations.
- Completed study activities.
- Learner-selected priorities.

Support:

- Calendar presentation.
- Daily checklist.
- Lesson tasks.
- Flashcard revision tasks.
- Practice assessments.
- Task completion.
- Rescheduling.
- Missed-day adjustments.
- Final revision periods.
- Manual edits.

Respect study-time constraints.

Explain infeasible workloads rather than generating unrealistic schedules.

Do not guarantee grades or invent examination-day proficiency forecasts.

## 5.9 Separate mock examination engine

Create a separate expanded assessment model.

Do not change the established classroom assessment contract unnecessarily.

Support:

- Reviewed topic selection.
- Bounded configurable question counts.
- Configurable duration.
- Appropriate difficulty settings.
- Immutable question snapshots.
- Durable attempts.
- Server-authoritative timing.
- Server-authoritative scoring.
- Safe resume behavior.
- Submission idempotency.

Initially prioritize deterministically gradable multiple-choice questions.

Add numerical and structured-answer types only with validated marking rules.

Do not introduce unverified LLM scoring for high-stakes examinations.

## 5.10 Practice mode

Support:

- Flexible progression.
- Optional hints.
- Appropriate immediate feedback.
- Topic-focused practice.
- Evidence-supported adaptive practice.

Keep practice distinct from protected examination attempts.

Do not reuse exposed answer keys in active examinations.

## 5.11 Examination mode

Support:

- Fixed questions.
- Server-authoritative deadlines.
- Timer display.
- Question navigation.
- Answer selection.
- Final confirmation.
- Durable submission.
- Controlled timeout behavior.
- Results after completion.

Do not expose correct answers prematurely.

Changing the browser clock must not extend the authoritative deadline.

Test duplicate tabs and interrupted attempts.

## 5.12 Examination results

Show:

- Authoritative total score.
- Correct and incorrect answer counts.
- Reliably measured time spent.
- Question outcomes.
- Topic-level assessment performance.
- Available explanations.
- Evidence-backed revision priorities.

Allow eligible mistakes to suggest flashcards and remedial lessons.

Preserve existing misconception inference and evidence requirements.

Do not treat every incorrect answer as a confirmed misconception.

## 5.13 Retention analytics

Extend analytics with:

- Review activity.
- Due-card backlog.
- Revision completion.
- Scheduler estimates.
- Assessment scores.
- Retest outcomes.

Clearly separate:

- Observed assessment performance.
- Self-reported recall.
- Estimated recall probability.
- Tentative misconceptions.

Do not combine these into unsupported mastery scores.

## 5.14 Import and export

Where feasible and safe, implement:

- CSV flashcard import.
- CSV flashcard export.
- Supported Anki-compatible formats after reviewing specifications.

Validate imported content and file sizes.

Do not execute imported scripts or templates.

Defer public deck sharing until privacy, copyright and moderation requirements receive separate approval.

## 5.15 Database and API

Introduce necessary incremental migrations for:

- Flashcard decks.
- Flashcards.
- Card sources.
- Review events.
- Scheduling state.
- Examination goals.
- Study plans.
- Study tasks.
- Mock examinations.
- Examination questions.
- Examination attempts.
- Examination answers.

Adapt naming to existing repository conventions.

Use owner-scoped relationships and uniqueness constraints.

Index due-card retrieval.

Preserve historical migrations.

Reuse existing authentication, gateway and durable job services.

Regenerate OpenAPI and TypeScript contracts.

## 5.16 Verification

Test:

- Flashcard generation.
- Card-type validation.
- Ownership.
- Deck management.
- Card editing.
- Source references.
- Cloze rendering.
- Image occlusion.
- Formula rendering.
- Duplicate detection.
- Review event idempotency.
- Scheduler determinism.
- Timezone boundaries.
- Due-card retrieval.
- Card changes.
- Study-plan constraints.
- Exam deadlines.
- Immutable examination attempts.
- Server timing.
- Duplicate submissions.
- Answer-key protection.
- Memory clearing.
- Source deletion.
- Derived-resource invalidation.
- Unsafe imported content.
- Cross-account isolation.

Capture actual screenshots of:

- Flashcard library.
- Deck details.
- Flashcard review.
- Cloze cards.
- Image occlusion.
- Revision centre.
- Study planner.
- Exam goals.
- Mock examination.
- Examination results.
- Retention analytics.

Create:

docs/PHASE_3L_REPORT.md

docs/FLASHCARD_SCHEDULER_GUIDE.md

docs/EXAM_PREPARATION_GUIDE.md

Use focused commits throughout this milestone.

Suggested final milestone commit:

feat: implement intelligent revision spaced repetition and exam preparation

Update the execution tracker and continue to Phase 3M.

# 6. Phase 3M — Advanced platform integration and final verification

## 6.1 Unified navigation

Integrate all implemented capabilities into one application.

Suggested navigation:

LEARN

- Dashboard.
- AI Classroom.
- Ask Anything.
- Educational Videos.
- Educational Podcasts.
- Interactive Whiteboard.

STUDY

- Study Materials.
- Study Notes.
- Flashcard Library.
- Smart Revision.

EXAM PREPARATION

- Study Planner.
- Mock Examinations.
- Exam Goals.

MY PROGRESS

- Learning Analytics.
- Lesson History.
- Student Memory.
- Settings.

Only expose implemented destinations.

For unavailable providers, display honest configuration-required states.

Do not advertise unfinished modules as working.

## 6.2 Consistent frontend experience

Preserve the Phase 3D visual identity:

- Refined white and red theme.
- Accessible dark mode.
- Consistent typography.
- Responsive sidebar.
- Mobile navigation.
- Restrained animations.
- Original agent identities.
- Loading states.
- Meaningful empty states.
- Accessible controls.
- Understandable errors.
- Safe educational rendering.

Avoid unnecessary visual clutter.

Ensure all learning modules feel like one coherent platform.

## 6.3 Cross-feature integration

Verify actual supported workflows:

Completed lesson
→ study notes.

Incorrect assessment
→ suggested flashcards.

Relevant misconception
→ personalized lesson.

Uploaded document
→ source-grounded tutor response.

Uploaded document
→ source-linked flashcards.

Teacher explanation
→ visual resource or educational video.

Classroom discussion
→ educational podcast.

Due flashcards
→ personalized study plan.

Mock examination result
→ evidence-backed revision recommendations.

Memory clearing
→ appropriate derived-resource invalidation.

Document deletion
→ retrieval and generation invalidation.

Preserve authoritative assessment evidence.

Prevent uncontrolled recursive resource generation.

## 6.4 Security review

Audit:

- Broken access control.
- Cross-account exposure.
- JWT verification.
- CSRF.
- Unsafe redirects.
- SSRF.
- File-upload vulnerabilities.
- Path traversal.
- Prompt injection.
- Cross-site scripting.
- Unsafe Markdown.
- Unsafe mathematical rendering.
- Arbitrary code execution.
- Unsafe media processing.
- Answer-key leakage.
- Insecure direct-object references.
- Secret exposure.
- Dependency vulnerabilities.
- Unbounded resource usage.
- Object-storage permissions.
- Stale jobs after deletion.

Fix reproducible issues.

Document unresolved high-risk problems as blockers.

Do not describe internal testing as an independent security audit.

## 6.5 Privacy and deletion

Review all data categories:

- Original documents.
- Extracted passages.
- Embeddings if used.
- Conversations.
- Study notes.
- Flashcards.
- Review history.
- Scheduler state.
- Exam goals.
- Study plans.
- Examination attempts.
- Audio recordings.
- Podcasts.
- Videos.
- Derived misconception resources.

Implement and test necessary ownership, deletion and invalidation mechanisms.

Prevent stale jobs from recreating deleted data.

Distinguish:

- Learning-memory clearing.
- Individual resource deletion.
- Conversation deletion.
- Full account erasure.
- Backup retention and erasure.

Do not promise unverified account or backup deletion.

Keep registration closed by default.

Do not process real student data.

## 6.6 Performance and cost

Measure actual applicable:

- API latency.
- Database query performance.
- Job queue latency.
- Frontend bundle size.
- Browser rendering.
- Document extraction.
- Retrieval.
- Flashcard scheduling.
- Examination processing.
- Audio generation.
- Video rendering.
- Storage consumption.
- Provider token usage.

Optimize verified bottlenecks.

Enforce appropriate quotas and provider budgets.

Do not report live costs or latency when no external requests occurred.

## 6.7 Educational quality evaluation

Extend the existing evaluation framework to cover:

- Teacher explanations.
- Quiz answer keys.
- Adaptive retests.
- Source-grounded answers.
- Study notes.
- Flashcards.
- Mathematical formulas.
- Visual explanations.
- Video storyboards.
- Podcast scripts.
- Mock examinations.

Use reviewed synthetic educational fixtures.

Separate:

- Structural validation.
- Deterministic correctness.
- Model-assisted evaluation.
- Human educational review.

Do not claim complete educational accuracy based solely on another language model.

## 6.8 End-to-end integration scenarios

Use synthetic learners to verify:

A. Authentication, classroom lesson, assessment and results.

B. Returning learner with relevant adaptive teaching and targeted retesting.

C. Document upload and source-grounded tutor response.

D. Flashcard generation, editing and review.

E. Scheduled reviews and updated due dates.

F. Exam goal and personalized study plan.

G. Mock examination and authoritative results.

H. Structured visual explanation and authorized resource access.

I. Podcast generation or voice tutoring when providers are configured.

J. Memory clearing during derived-resource generation.

K. Document deletion during pending processing.

L. Unauthorized access attempts across learners.

M. Worker interruption during resource generation.

Use actual integrated components wherever possible.

Distinguish mocked browser tests, simulated providers, actual rendering, real database integration and live provider verification.

## 6.9 Accessibility

Review:

- Keyboard navigation.
- Screen-reader behavior.
- Focus management.
- Color contrast.
- Reduced motion.
- Responsive reflow.
- Accessible forms.
- Accessible charts.
- Mathematical content.
- Flashcard interactions.
- Audio transcripts.
- Video captions.
- Whiteboard alternatives.
- Examination timer announcements.

Target WCAG 2.2 AA.

Do not claim full compliance from automated checks alone.

## 6.10 Final visual verification

Capture actual desktop and mobile screenshots of major implemented screens:

- Authentication.
- Dashboard.
- Classroom.
- Assessment.
- Results.
- History.
- Memory controls.
- Ask Anything.
- Study materials.
- Document preview.
- Study notes.
- Flashcard library.
- Flashcard review.
- Revision centre.
- Study planner.
- Exam goals.
- Mock examination.
- Examination results.
- Educational video library.
- Video player.
- Whiteboard.
- Podcasts.
- Character presentation.
- Dark mode.
- Error states.
- Empty states.

Use synthetic data.

Do not substitute design mockups for screenshots of implemented features.

## 6.11 Staging verification

Revisit the Phase 3H Docker blocker.

If Docker becomes available:

- Build actual container images.
- Validate Compose.
- Initialize the database.
- Apply migrations.
- Initialize checkpoints separately.
- Start the supported single-worker topology.
- Verify service health.
- Run synthetic smoke tests.
- Perform an authorized disposable-data restore drill.

If Docker remains unavailable, document the blocker.

Do not claim runtime verification from static topology checks.

Do not deploy publicly.

## 6.12 Complete automated verification

Run applicable:

- Locked Python dependency installation.
- Clean npm installation.
- Ruff lint.
- Ruff formatting.
- Complete backend pytest suite.
- SQLite integration.
- Real PostgreSQL integration.
- Alembic migrations.
- Schema drift.
- Concurrency tests.
- Business fencing.
- Checkpoint recovery.
- Worker restart recovery.
- API integration.
- Browser regression tests.
- Integrated full-stack tests.
- Accessibility checks.
- ESLint.
- TypeScript.
- Next.js production build.
- OpenAPI regeneration.
- Generated contract consistency.
- Upload security tests.
- Document extraction tests.
- Media rendering tests.
- Audio tests.
- Flashcard scheduler tests.
- Examination security tests.
- Dependency security scans.
- Secret-pattern scans.
- Restricted-file scans.
- Documentation link checks.

Require actual process exit results for complete-suite verification.

Report exact passed, failed, skipped, blocked and not-executed results.

Do not weaken assertions or conceal failures.

Create:

docs/PHASE_3M_REPORT.md

Suggested milestone commit:

feat: integrate and verify advanced AI learning platform

# 7. Universal security and architecture requirements

Apply throughout the remaining milestones:

- Verified authentication determines learner identity.
- All private resources are owner-scoped.
- Never trust arbitrary client ownership claims.
- Never expose private storage paths.
- Never expose answer keys before permitted completion.
- Never expose raw LangGraph checkpoints.
- Treat uploaded and generated content as untrusted.
- Use typed and bounded request contracts.
- Preserve durable idempotency.
- Use incremental migrations.
- Preserve historical data.
- Keep database transactions short.
- Avoid external calls inside business transactions.
- Prevent stale-epoch and stale-generation writes.
- Preserve accepted deterministic scores.
- Enforce bounded retries and resource limits.
- Enforce provider budgets.
- Isolate document and media processing.
- Keep one graph worker per database.
- Do not claim exactly-once provider execution.
- Do not fabricate production responses.
- Do not expose authentication tokens or credentials.
- Do not log sensitive learner content.
- Do not enroll real students.
- Do not bypass branch protection.

# 8. Documentation deliverables

Maintain:

- README.md.
- docs/PRD.md.
- docs/ARCHITECTURE.md.
- docs/DATABASE.md.
- docs/API_SPEC.md.
- docs/UI_UX.md.
- docs/DESIGN_SYSTEM.md.
- docs/SECURITY.md.
- docs/TESTING.md.
- docs/ROADMAP.md.
- docs/TASKS.md.
- docs/TECH_STACK.md.
- docs/PHASE_3_EXECUTION_STATUS.md.

Maintain the individual milestone reports.

Create or update:

docs/PHASE_3_FINAL_REPORT.md

docs/COMPLETE_APPLICATION_GUIDE.md

docs/LOCAL_DEVELOPMENT_SETUP.md

docs/PLATFORM_ARCHITECTURE.md

docs/EXTERNAL_SERVICE_CONFIGURATION.md

docs/SECURITY_AND_PRIVACY_REVIEW.md

docs/DEPLOYMENT_READINESS.md

Include actual architecture, database relationships, API inventory, frontend routes, dependencies, environment configuration, Windows startup commands, screenshots, verification results, limitations and deployment prerequisites.

Do not document proposed functionality as implemented.

# 9. Version control and execution continuity

Continue the existing feature/phase-3-completion branch or a verified appropriate descendant.

Preserve all completed commits.

Use separate reviewable commits for meaningful implementation checkpoints.

Do not combine all remaining development into one enormous commit.

Do not force-push, rewrite published history, push directly to main or merge automatically.

If sandbox GitHub authentication is unavailable, preserve local commits and provide exact authenticated PowerShell publication instructions.

Maintain docs/PHASE_3_EXECUTION_STATUS.md.

Record:

- Current branch.
- Latest stable commit.
- Current milestone.
- Completed implementation slices.
- Actual test results.
- Outstanding blockers.
- Next precise implementation task.
- Safe resume instructions.

If interrupted, preserve verified work and continue independent tasks that are not blocked.

Do not stop solely to request individual milestone authorization.

# 10. Outstanding acceptance gates

Preserve all open gates:

- Docker image builds.
- Docker runtime verification.
- Staging restore drill.
- Live Gemini verification.
- Live Supabase verification.
- Formal Phase 2 acceptance.
- Independent educational accuracy review.
- Full accessibility review.
- Distributed checkpoint fencing.
- Production privacy and retention approval.
- Real student enrollment authorization.
- Unconfirmed cause of earlier Windows host stalls and sign-in timeout.
- Complete regression and teardown verification for the latest Phase 3I work.

Keep implementation completion separate from automated verification, live-service verification, independent review, privacy approval and production readiness.

Do not mark blocked features as complete.

Do not deploy publicly or purchase external services.

# 11. Final deliverables

Provide:

1. Actual Phase 3I–3M implementation status.
2. Complete implemented feature inventory.
3. Project directory structure.
4. Frontend route inventory.
5. API endpoint inventory.
6. Database schema and migration history.
7. New dependencies and justification.
8. Actual application screenshots.
9. Exact test results.
10. Security verification.
11. Educational evaluation.
12. Git commit history.
13. GitHub publication status.
14. Required environment variables.
15. External service configuration.
16. Complete local Windows startup instructions.
17. Known limitations.
18. Pending live verification.
19. Docker and staging status.
20. Phase 4 readiness assessment.

Save this continuation brief in the repository before proceeding.

Start with durable document processing immediately.

Complete the remaining Phase 3I work, then continue sequentially through Phase 3J, 3K, 3L and 3M.

Do not begin Phase 4 automatically.