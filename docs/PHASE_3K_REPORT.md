# Phase 3K report

## Browser-local voice checkpoint

The tutor supports opt-in dictation through a provider-neutral voice interface. The browser adapter requires on-device recognition. The learner starts the microphone, can stop or cancel, and reviews and edits the transcript before copying it into the question field. Asking the tutor remains a separate action through the existing owner-scoped workflow. Raw audio and unconfirmed transcripts are kept out of application storage. Dictation is limited to 30 seconds and 500 transcript characters.

Tutor answers and whiteboard step descriptions can be read aloud using a browser voice that reports local service and matches the document language. The playback status changes on the real utterance start event. Narration is capped at 6,000 characters and 120 seconds. Switching the visual step or withdrawing a tutor answer unmounts its playback control and cancels its session. Narration and dictation share one active browser session. The text remains available throughout.

Support depends on installed browser language data and local voices. The application asks the browser for microphone access only when the learner starts dictation. Browser API availability varies by device. See [on-device recognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/processLocally) and [speech utterances](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance).

Physical microphone and speaker verification, character artwork and motion, generation accounting for a future server provider, and educational podcasts remain open. The browser adapter produces device playback without a persisted audio asset. Phase 3L and Phase 3M remain pending.

## Verification

ESLint and the production Next.js build including TypeScript passed. The signed tutor Chromium scenario passed in 23.0 seconds with exit code 0. It used synthetic browser speech events and the real application gateway and worker. It verified opt-in activation, cancellation, editing and confirming a transcript separately from asking, and playback status driven by utterance start. [Transcript review screenshot](phase-3k-screenshots/tutor-transcript-review.png)

Astryx Core could not be downloaded. The controls use the existing workspace form and button treatments.

## Character and device checkpoint

Original SVG portraits provide distinct shapes for the Teacher, Classmate, Quiz Master and Tracker. Their text labels remain accessible and the decorative graphics are hidden from assistive technology. Whiteboard narration shows the Teacher portrait during preparation and playback. Motion begins only on the utterance start event and is suppressed under reduced motion.

The unmocked headless Chromium capability probe exposed the local-recognition flag and reported zero local voices. A separate optional language-pack availability probe crashed the headless target before returning a result. The application does not call that optional method. This environment supplied no physical microphone or speaker confirmation. Test speech events verify application control flow.

ESLint and the Next.js production build including TypeScript passed after the portrait change. All five signed Chromium integration scenarios passed in 1.2 minutes, exit 0. The classroom scenario checked role labels and decorative portrait semantics across lesson, practice and results. [Classroom portraits](phase-3k-screenshots/classroom-portraits.png)

## Voice resilience and physical-device verification

Permission denial, unavailable on-device language data, no detected speech and other capture errors now expose distinct text fallbacks. A draft only becomes reviewable after a clean end event. Cancelled or failed sessions discard late results. Voice controls cancel on navigation and page hide. The narration stop action remains available during playback if the local voice inventory changes.

The [Windows Chrome and Edge guide](VOICE_AND_AUDIO_GUIDE.md) uses loopback fixtures and unmodified browser speech APIs. It separates synthetic browser-event verification from results that require a real microphone, installed speech components and audible output.

Proposed scope reduction for owner review: keep the core device-local voice experience as the initial release boundary and schedule the complete educational podcast workflow as a later feature increment. Device playback does not produce the persistable audio required for that workflow. The existing podcast requirements remain open pending a scope decision. Educational video remains deferred.

## Regression checkpoint

The corrected run passed all five signed Chromium scenarios in 1.2 minutes (exit 0). It exercised unsupported recognition, permission denial, missing language pack and voices, no speech, capture failure, cancellation, edited confirmation, playback interruption, single-session arbitration, step change cleanup, page hide and reduced motion. The first run reported four passes and one fixture-counter failure (exit 1). The corrected expectation accounts for a full-page reload resetting the synthetic event counter. Product assertions and deadlines were preserved.

SQLite backend regression passed 191 tests, with 48 PostgreSQL cases skipped (102.20 seconds, exit 0). Ruff lint and formatting, ESLint, explicit TypeScript check, production Next.js build and both API-contract consistency checks passed. This is the core implementation boundary. Device acceptance and the recommended podcast scope decision remain open.

The standalone Windows Chromium suite passed all 23 cases in 2.5 minutes (exit 0), including the three previously failing assessment cases. The original deadlines and assertions were unchanged. This confirms the current run. The underlying cause of the earlier failures remains unresolved.

The full backend regression with the disposable PostgreSQL instance passed 239 tests (433.92 seconds, exit 0). That run started before Phase 3L tests were added. The deck migration and signed API are verified separately in the Phase 3L report.

The PR #21 post-merge Foundation workflow passed 241 backend tests, 23 Chromium regressions and six integration scenarios with successful frontend and contract verification. This adds hosted automated evidence. Physical voice acceptance and the podcast proposal remain open. [Foundation run](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47673427302)
