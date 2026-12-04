# Phase 3I private document intake checkpoint

Phase 3I has started with a private backend intake slice. An active authenticated learner can ingest bounded plain text and PDF, list scoped metadata, read extracted text by page and delete the original and extracted text atomically. Outputs contain display metadata and extracted text. The storage row keeps uploaded bytes private and represents an intake only after extraction succeeds.

The API uses the existing learner verification and repo transaction locks. SHA-256 deduplication is scoped to one learner and enforced in the database. Every list, preview and delete filters by verified owner. The raw-body route applies its own deadline and 2 MiB limit after authentication. Existing classroom command limits are unchanged. The pypdf 7.2.0 parser runs in a separate bounded subprocess with external JBIG2 disabled. No synthetic runtime responses or paid services were added. [Parser configuration](https://pypdf.readthedocs.io/en/7.2.0/user/security.html)

The first PDF test exposed that pypdf 7 removed legacy module-level limit setters. The implementation uses the pinned release's configuration API and the intake subsequently passed on SQLite and PostgreSQL. The first migration test run still expected revision 0005. The migration assertions were updated for the new head. The final run passed all eight intake, migration and existing signed classroom API cases on SQLite and real PostgreSQL in 84.58 seconds. Ruff lint and formatting passed. OpenAPI and TypeScript contracts were regenerated.

## Next implementation task

Put the document library behind the existing same-origin gateway with explicit binary and filename limits, add browser upload, preview and delete controls, and test ownership and cancellation. Then introduce deterministic segments and bounded retrieval before wiring citations, conversational tutoring and notes. Use the Phase 3I acceptance criteria from the recovered self-contained brief. The current backend commits only ready rows. Durable processing status and recovery, configurable retention, further file formats and original-file storage adapters still need implementation and verification.

Screenshots are pending the learner UI. Docker runtime and all live-service, educational review, formal acceptance, accessibility, privacy, enrollment and distributed checkpoint fencing gates remain open.