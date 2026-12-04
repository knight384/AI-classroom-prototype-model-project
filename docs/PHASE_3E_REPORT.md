# Phase 3E implementation report

Phase 3E adds assessment submission and feedback to the protected Classroom workspace. It uses the Phase 3C API and the Phase 3D layout, theme, and topic catalog.

## Learner experience

- The learner can move between three questions, revise selected options, see which questions are answered, and review a final confirmation. Validation focuses the first unanswered question. Navigation, checked answers, review, and result states have visible text or native accessibility semantics.
- Draft answers live in component memory. Learner, lesson, or gate changes discard the draft. Page reload and sign-in also clear it. Drafts never enter browser storage.
- The API accepts one confirmed answer set with the current gate token and an opaque idempotency key. An uncertain response keeps the original body and key. The retry action fetches the lesson first and only retries the same intent if the current gate and question membership still match. Conflict handling reloads authoritative state. Session expiration offers sign-in and preserves the draft until navigation. The validated return URL reloads the protected lesson after sign-in. The server checks ownership before returning current state.
- A receipt moves the UI into a processing state. The UI respects polling hints, tolerates a briefly stale snapshot, and stops on terminal status or unmount. It presents backend aggregate grades, detailed outcomes, correct choices, Tracker feedback, and adaptively targeted retests from the learner projection. A recovery snapshot can retain an aggregate grade even if detailed feedback is unavailable.
- Native radios, a progress element, focus restoration, alert/status announcements, and responsive light and dark surfaces support the assessment flow. Formal assistive-technology and accessibility review remain open.

## API integration

The same-origin frontend gateway serves the existing lesson read and answer submission endpoints. The POST body contains the gate token and three question/choice pairs. The browser uses the idempotency header and the response receipt to reconcile uncertain writes. FastAPI, business database, worker, and generated schemas have no Phase 3E changes. Grades, answer keys and misconception state come from the backend's learner projection.

## Verification

| Check | Actual result |
| --- | --- |
| Backend setup and quality | Locked uv sync, Ruff lint and Ruff formatting passed. |
| Backend regressions | 209 passed, 0 failed, 0 skipped in 16m 13s with SQLite and a real PostgreSQL 18.7 instance. This includes authentication, ownership, durable acceptance and replay, answer-key protection, checkpoint recovery, and adaptive follow-up. |
| Frontend baseline | All 13 Phase 3D Chromium cases passed before this change. |
| Frontend clean setup and quality | Strict npm ci installed 241 packages in a clean export. OpenAPI TypeScript regeneration produced a byte-identical file. Final ESLint, TypeScript and Next.js 16.4.6 production build passed. |
| Final Chromium regression | 19 passed, 0 failed, 0 skipped. The 13 existing scenarios and 6 assessment scenarios ran against the actual Next.js gateway with an explicit synthetic transport. |
| Full-stack walkthrough | Passed a separate loopback browser walkthrough through the same-origin gateway, FastAPI, migrated SQLite, the durable LangGraph saver and the real worker. It created an Ohm’s law lesson, scored 2 of 3, showed Tracker feedback, generated a targeted Electric power retest and resolved the observation on submission. Synthetic JWTs and a test-only model provider replaced external services. An initial walkthrough timed out on the retest because the test provider selected the wrong quiz fixture. Selecting by exact topic fixed the harness. |
| Accessibility evidence | Chromium checked keyboard radio selection, incomplete-answer focus, modal Escape and focus restoration, native progress labels, and horizontal reflow at 390 CSS pixels. Existing browser cases verified the theme switch and reduced-motion treatment. Inspected light and dark captures. |
| Publication hygiene | Staged secret-pattern scan, restricted-file scan, Markdown file-link check and Git diff check passed. |

An initial ESLint run found an unused import, which was removed. An earlier Chromium run passed 18 of 19 cases. Its recovery screenshot waited for an element absent from that state, and the screenshot helper was corrected before the final run.

## Screenshots

Chromium captured the running Next.js production build with synthetic educational data. The explanation deliberately includes the existing inert markup fixture.

- [Desktop assessment](phase-3e-screenshots/assessment-desktop.png)
- [Mobile assessment](phase-3e-screenshots/assessment-mobile.png)
- [Selected answers](phase-3e-screenshots/answers-selected.png)
- [Submission confirmation](phase-3e-screenshots/submission-confirmation.png)
- [Assessment processing](phase-3e-screenshots/assessment-processing.png)
- [Detailed results](phase-3e-screenshots/detailed-results.png)
- [Tracker feedback](phase-3e-screenshots/tracker-feedback.png)
- [Dark mode with unavailable feedback](phase-3e-screenshots/dark-results.png)
- [Recovery-required aggregate score](phase-3e-screenshots/recovery-required.png)

## Remaining gates

Live Gemini, live Supabase, independent educational review, and formal accessibility review remain open. The local branch is based on main at `31e2f99`, which includes Phase 3D through PR #13. GitHub CLI returned HTTP 401 in the sandbox. Branch publication, draft pull request and GitHub CI are pending. The branch is ready for review after publication and CI. Phase 3F needs separate authorization.

## PR #16 browser CI correction

The correction makes scoring and completion independently observable in the assessment test and isolates parallel fixture lessons. [Correction and verification](PHASE_3G_REPORT.md#pr-16-browser-ci-correction).
