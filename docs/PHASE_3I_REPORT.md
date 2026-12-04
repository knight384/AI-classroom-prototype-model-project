# Phase 3I private document intake checkpoint

Phase 3I has started with a private backend intake slice. An active authenticated learner can ingest bounded plain text and PDF, list scoped metadata, read extracted text by page and delete the original and extracted text atomically. Outputs contain display metadata and extracted text. The storage row keeps uploaded bytes private and represents an intake only after extraction succeeds.

The API uses the existing learner verification and repo transaction locks. SHA-256 deduplication is scoped to one learner and enforced in the database. Every list, preview and delete filters by verified owner. The raw-body route applies its own deadline and 2 MiB limit after authentication. Existing classroom command limits are unchanged. The pypdf 7.2.0 parser runs in a separate bounded subprocess with external JBIG2 disabled. No synthetic runtime responses or paid services were added. [Parser configuration](https://pypdf.readthedocs.io/en/7.2.0/user/security.html)

The first PDF test exposed that pypdf 7 removed legacy module-level limit setters. The implementation uses the pinned release's configuration API and the intake subsequently passed on SQLite and PostgreSQL. The first migration test run still expected revision 0005. The migration assertions were updated for the new head. The final run passed all eight intake, migration and existing signed classroom API cases on SQLite and real PostgreSQL in 84.58 seconds. Ruff lint and formatting passed. OpenAPI and TypeScript contracts were regenerated.

## Next implementation task

Use the verified library and retrieval baseline to implement owner-scoped tutor conversations and generated answers. Persist references to actual returned passages and revalidate them at publish and read time. Then add editable study notes and supported exports. Use the Phase 3I acceptance criteria from the recovered self-contained brief. The current backend commits only ready rows. Durable processing status and recovery, configurable retention, further file formats and original-file storage adapters still need implementation and verification.

Docker runtime and all live-service, educational review, formal acceptance, accessibility, privacy, enrollment and distributed checkpoint fencing gates remain open.
## Verified library and retrieval

The browser library supports bounded upload through the authenticated same-origin gateway, duplicate acknowledgment, plain-text page preview and confirmed deletion. The integrated Chromium test passed through Next.js, FastAPI and migrated SQLite using synthetic identity. It verified rejection of signed-out reads, cross-origin and oversized uploads, inert markup, 390-pixel reflow, dark mode, keyboard cancellation, deletion and a subsequent 404 preview. The original integrated classroom scenario and all 23 browser regression cases also passed. ESLint, TypeScript and the Next.js production build passed.

- [Mobile study library](phase-3i-screenshots/study-mobile.png)
- [Desktop study library in dark mode](phase-3i-screenshots/study-desktop-dark.png)

Deterministic lexical retrieval now returns bounded passages with stable IDs, document names, page references, offsets and an extraction version. Owner filtering applies before extracting page contents into the service. Both SQLite and PostgreSQL intake tests passed after adding assertions for stable references, foreign-owner exclusion and post-delete retrieval. Pending task invalidation still needs a persistence design when asynchronous generation is introduced.
