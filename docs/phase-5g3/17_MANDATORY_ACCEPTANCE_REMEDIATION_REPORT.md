# Mandatory Phase 5G.3 acceptance remediation

Ready for draft PR preparation at the owner review checkpoint. Five remediation areas have local engineering evidence. The current complete suites passed 429 tests. This does not establish live model quality, hosted CI for this revision or operational acceptance. DV01–DV14 and the Phase 4 handback remain open. Production and real-pilot readiness remain NO-GO. No Phase 5H or 5I implementation.

## Scope and traceability

The working baseline is PR #44 at 3bec9c0. Earlier local 426-pass evidence and all original failed runs remain in [regression history](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md). No change to canonical Teacher, Classmate, Quiz Master or Tracker generation, lexical retrieval, LangGraph ownership, scoring, memory authority or FSRS.

| Requirement | Previous gap | Implementation and file | Automated observation | Limit and disposition |
|---|---|---|---|---|
| Replay and authorization | Guide ID alone could resolve differently | tutor_contracts.py, storage/tutor_jobs.py, characters/teaching.py and tutor.py store a server-only typed snapshot in job JSON and bind it into the digest. Publication carries the guide, mode and version. | test_tutor_jobs.py claims in an exiting subprocess, expires the lease, substitutes a different runtime profile, checks replay and a changed-mode conflict and observes the original structure and version. Also exercises unknown versions, mismatched methods, inactive and expired grants. | Pass for supported 1.0 profiles. A legacy job without a snapshot uses the available profile. Maintain compatible readers and drain old workers before enabling new writes. The snapshot does not freeze the provider model or current memory. |
| Direct and Socratic learning | No reversible approach controls | tutor-workspace.tsx and the teaching module provide nine explicit approaches. Prior question and mode context is bounded and scoped to the same source set. | tutor.spec.ts changes six choices without submitting, then explicitly requests a question, hint and worked example in the same conversation. Browser fixture checks the trusted mode via different synthetic answers. Backend rejects arbitrary identifiers. | Engineering pass. No automatic generation, mastery signal or promise of model adherence. |
| Contextual handoffs | Separate tools required manual context recovery | tutor-workspace.tsx links per cited immutable document ID. visual-generation.tsx, notes-workspace.tsx and card-generation.tsx check the authorized list. exam-goals.tsx verifies a page return link without changing goals. | Browser checks matching diagram and note selection, card URL and deck entry, reviewed goal return link and zero classroom POSTs on destination load. Existing suites cover manual acceptance, withdrawal and grading. | Pass within existing tools. Documents use immutable upload identity. Replacement needs a new ID. Generation uses the whole document, not a quotation. Planning uses reviewed topics only. |
| Withdrawal during narration | Reopening was necessary | withdrawal.ts, study-api.ts, auth-form.tsx and tutor-workspace.tsx notify, abort, stop speech and remove previews. | tutor.spec.ts deletes via the real library in another tab while previewing during both queued and active speech, fires late callbacks and checks the old account disappears on logout. Service tests fence deletion during pending generation. Existing reopen checks remain. | Pass at event receipt. No guaranteed remote push. Browser speech is synthetic. Stop waiting only ends local observation of an accepted job. |
| Evidence and quality | No adversarial comparison or calculation example | tutor.py validates conflict references and substitutes a clarification. test_tutor_jobs.py exercises two private documents, ambiguous text, a learner error, withdrawal, fabricated citations and calculation output. | Synthetic responses preserve both competing source IDs, discard an invented agreement, abstain on ambiguity and retain a correction and the fixture result of 2 A. Withdrawn turns lose citations. | Pass for application contracts. Correctness of unflagged model claims, mathematical reasoning and real educational quality remain unverified. |

[Capture manifest](SCREENSHOT_MANIFEST.md) · [Handover](16_PHASE_5H_IMPLEMENTATION_HANDOVER.md)

All code paths are relative to apps/api/classroom and apps/web/src/components/workspace unless otherwise noted. The change set also includes openapi.json, api.generated.ts, tests/browser_server.py, integration/tutor.spec.ts and the tracking and evidence documents. No dependency, migration, external asset, live provider, paid operation or deployment. Preserve a single graph worker per database, Phase 4 handback and DV01–DV14, external identity permissions, full accessibility, device, performance, live provider and independent educational review. Educational video stays deferred and podcast and OCR decisions remain open.

Suggested commit after approval — feat: pin tutor teaching profiles and connect grounded study workflows

## Verification

| Local run | Result | Exit |
|---|---:|---:|
| Complete backend, SQLite and disposable PostgreSQL | 362 passed in 290.36 s | 0 |
| Standalone Chromium | 43 passed in 93.87 s harness time | 0 |
| Signed Chromium | 24 passed in 159.718 s harness time | 0 |
| Focused intake, tutor and citation runs | 23 passed in 22.97 s and 23 in 30.45 s | 0 each |
| Focused browser runs | 4 passed, then 2 after expanding mode and account coverage | 0 each |
| Explicit incorrect-premise fixture after the full run | 2 passed in 8.98 s | 0 |
| Baseline and candidate browser transfer probes | 1 passed each | 0 each |

Only the first three rows count toward 429. The last backend change made the learner's incorrect premise explicit in test data and asserted its presence. The runtime was unchanged. Prior 426-pass results and historical failures remain separate. The initial remediation lint found import and line-length issues, corrected before final checks. Final Ruff, 183-file formatting, offline uv lock and sync checks, production build, ESLint, TypeScript, npm ls, OpenAPI equality and regenerated TypeScript comparison all exited 0. The copied npm tree still reported two pre-existing extraneous packages, @emnapi/runtime and @img/sharp-wasm32. No installation or dependency edits. The security assertions in test_study_documents.py remain unchanged.

## Performance and invalidation boundary

Two single-run production probes used fresh signed 390×844 Chromium pages on loopback, the prior 5G.3 build and the remediated build against the same synthetic backend. Unique initial scripts were gzip-compressed individually. Tutor transfer changed from 157,911 to 159,006 bytes (+1,095). Classroom changed from 154,217 to 154,415 (+198). Both are below the 15 KiB growth allowance. Keyboard guide opening to visible choices measured 95 to 75 ms for the tutor and 101 to 72 ms for classroom. These are single observations including Playwright, not percentile estimates.

Six mode changes took 113 ms in the complete run (200 and 134 ms in focused runs). The pending indicator appeared after 27 ms. Changing modes did not increase the counted tutor POSTs. Destination tabs use their existing authorized reads. Planning checks document metadata only when opened with a reference. No source text is embedded in a URL. Learners must still explicitly request generation and accept drafts.

After observing the successful deletion response, the complete signed test observed the source notice, preview removal and synthetic audio cancellation within 40 ms for active speech and 35 ms for queued speech. Earlier focused observations were 63 and 39 ms. Timing starts after the DELETE response is observed and includes test automation. It excludes network transit and may miss earlier notification delivery. No late callback restored playback. The current tab receives a local event. Other same-origin tabs can receive a BroadcastChannel invalidation. Returning to a visible tutor checks the ready list. A remote device or silent background deletion has no instantaneous delivery guarantee. Physical speech hardware was not tested.

Preserve earlier 5D, 5E and 5F navigation, retrieval, revoked preview and tail latency follow-ups for 5I, including full INP, CLS, physical devices and retained memory. No thresholds changed.
