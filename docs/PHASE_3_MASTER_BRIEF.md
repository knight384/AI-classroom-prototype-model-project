# Phase 3 master brief availability

The complete original self-contained Phase 3I–3M brief is unavailable here. The previously recovered connector response included all of section 6 (Phase 3I) and section 7 through part of 7.6 (Phase 3J verification). It ended mid-item after “Unsafe input re”. The remainder of 7.6, any later Phase 3J material, and the full detailed sections for 3K, 3L and 3M were not recovered. Do not treat the milestone headings below as substitutes for the missing acceptance criteria.

The following is the verbatim user-supplied study-notes continuation brief. Its initial checkpoint records the branch when the instructions were supplied. See the execution tracker for current progress. Keep the recovered original separate if a complete copy becomes available.

---

Continue Phase 3I implementation from the latest verified checkpoint.

Current branch:

feature/phase-3-completion

Latest local commit:

77b69f6

The working tree is clean.

Completed Phase 3I components:

- Private owner-scoped plain-text and PDF ingestion.
- Document deduplication.
- Page-level extracted-text previews.
- Authenticated study library.
- Deterministic lexical retrieval.
- Stable source references.
- Private tutor conversations.
- Conversation creation, renaming and deletion.
- Source-grounded tutor responses.
- Source revalidation before publication.
- Source withdrawal following document deletion.
- Authenticated Ask Anything frontend.
- Page-linked citations.

Latest verification:

- 23 Chromium regression cases passed.
- Three integrated full-stack scenarios passed.
- Ruff, ESLint, TypeScript and Next.js production build passed.
- Staging topology verification passed.

The integrated scenarios used a synthetic provider. Do not mark live Gemini verification complete.

Read AGENTS.md, PHASE_3_EXECUTION_STATUS.md, PHASE_3I_REPORT.md and DOCUMENT_INTELLIGENCE_GUIDE.md.

Inspect the actual implementation before making changes.

Do not repeat the completed document library or tutor functionality.

## 1. Immediate task: Private AI study notes

Implement complete private study-note functionality using the existing provider abstraction, retrieval service, authenticated gateway and ownership conventions.

Support note generation from:

- Completed classroom lessons.
- Selected uploaded documents.
- Reviewed curriculum topics.

Generate validated structured educational content, including:

- Title.
- Concept summary.
- Key definitions.
- Important formulas.
- Worked examples.
- Common mistakes.
- Revision questions.
- Source references where applicable.

Do not invent quotations, page numbers or document citations.

Distinguish model-generated educational explanations from directly supported source information.

## 2. Persistence and ownership

Implement necessary incremental migrations and typed repositories.

Support:

- Creating notes.
- Listing private notes.
- Opening notes.
- Renaming notes.
- Editing notes.
- Saving notes.
- Deleting notes.
- Safe plain-text export.

Derive ownership exclusively from verified learner identity.

Prevent cross-account access.

Preserve existing migrations and API contracts.

Use bounded note content and generation requests.

Consider revision or version controls to prevent concurrent edits from silently overwriting newer changes.

## 3. Source revalidation and deletion

Reuse the existing tutor citation and document-ownership protections.

Revalidate source documents and passages:

- Before generation.
- Before durable publication.
- When reading source-linked notes.
- Before exporting source-linked content.

Ensure a deleted document cannot be retrieved through previously generated notes.

Define explicit semantics for generated notes that depend on deleted documents, including notes that the learner has subsequently edited.

Do not silently expose withdrawn source content or erase unrelated learner-authored content.

Prevent stale generation work from recreating deleted resources.

Test document deletion during note generation and after note creation.

## 4. Frontend study-note workspace

Implement an authenticated study-note interface using the existing design system.

Support:

- Private note library.
- Generate notes.
- Select eligible learning sources.
- Display actual generation status.
- Open and edit notes.
- Save changes.
- Source citation links.
- Delete confirmation.
- Plain-text download.
- Loading and empty states.
- Safe error handling.
- Desktop and mobile layouts.
- Light and dark themes.
- Keyboard navigation.

Reuse existing safe content-rendering components.

Do not execute generated HTML, JavaScript, SVG or other executable content.

Do not display fake notes or fake generation progress.

## 5. Verification

Add tests covering:

- Note generation.
- Invalid generated schemas.
- Lesson-based notes.
- Document-grounded notes.
- Reviewed-topic notes.
- Note editing.
- Note deletion.
- Ownership isolation.
- Duplicate generation requests.
- Concurrent edits.
- Source-reference validity.
- Source deletion during generation.
- Source deletion after publication.
- Plain-text export.
- Provider failure.
- Unsafe generated content.
- Mobile responsiveness.
- Authenticated gateway behavior.

Add an integrated Chromium scenario using the actual gateway, FastAPI, database and explicit synthetic provider.

Capture actual screenshots of the note library, editor, source citations and mobile interface.

Run applicable backend and frontend regression suites.

Report exact passing, failing, skipped and blocked results.

Commit this implementation separately.

Suggested commit:

feat: implement private AI study notes and source-aware export

## 6. Finish remaining Phase 3I requirements

After the study-note checkpoint, continue implementing and verifying:

- Additional safe document formats where feasible, including DOCX, PPTX and images.
- Bounded extraction and file-processing security.
- Durable document-processing states and recovery.
- Durable generation jobs for expensive tutor and note operations where required by the master brief.
- Private storage abstraction.
- Configurable retention.
- Source and resource deletion propagation.
- Stale-job invalidation.
- Per-learner upload and generation limits.
- Full backend regression suite.
- Browser regressions.
- Integrated application scenarios.
- Documentation and actual screenshots.

The current implementation uses synchronous tutor generation and commits only ready document rows. Do not overlook the remaining durable processing and recovery requirements.

Do not mark Phase 3I complete until all applicable acceptance criteria have been implemented or explicitly identified as blocked.

## 7. Persistent master brief

The execution tracker records that previous connector responses truncated the detailed requirements for later milestones.

To avoid repeated retrieval failures, save the complete previously supplied self-contained Phase 3I–3M master implementation brief in:

docs/PHASE_3_MASTER_BRIEF.md

If the entire original brief is unavailable, do not reconstruct missing sections or falsely mark the file complete.

Record the exact missing sections and continue independently authorized Phase 3I work.

Use the stored master brief as the authoritative implementation reference for subsequent sessions.

## 8. Subsequent milestones

Once Phase 3I reaches a stable verified implementation boundary, continue through:

- Phase 3J: Structured visual learning, educational videos and interactive whiteboards.
- Phase 3K: Voice learning, educational podcasts and original AI characters.
- Phase 3L: Intelligent flashcards, spaced repetition, study planners and mock examinations.
- Phase 3M: Advanced integration, security, performance and final verification.

Follow the detailed master brief.

Do not stop solely to request further milestone approval.

Maintain separate reviewable commits, automated tests, screenshots, implementation reports and execution checkpoints.

Update docs/PHASE_3_EXECUTION_STATUS.md to reflect actual current status. Remove outdated next-task statements from the current-status table while preserving historical checkpoint records.

## 9. Outstanding verification gates

Preserve:

- Docker image builds and runtime verification.
- Staging restore drill.
- Live Gemini verification.
- Live Supabase verification.
- Formal Phase 2 acceptance.
- Independent educational review.
- Full accessibility review.
- Distributed checkpoint fencing.
- Production privacy and retention approval.
- Real student enrollment approval.
- Unconfirmed root cause of the earlier Windows host stalls.

One graph worker per database remains mandatory.

Do not deploy publicly, incur unauthorized costs, bypass branch protection, automatically merge pull requests or begin Phase 4.

Start implementing private AI study notes now.