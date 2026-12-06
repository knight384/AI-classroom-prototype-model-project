# Phase 3K report

## Browser-local voice checkpoint

The tutor supports opt-in dictation through a provider-neutral voice interface. The browser adapter requires on-device recognition. The learner starts the microphone, can stop or cancel, and reviews and edits the transcript before copying it into the question field. Asking the tutor remains a separate action through the existing owner-scoped workflow. Raw audio and unconfirmed transcripts are kept out of application storage. Dictation is limited to 30 seconds and 500 transcript characters.

Tutor answers and whiteboard step descriptions can be read aloud using a browser voice that reports local service and matches the document language. The playback status changes on the real utterance start event. Narration is capped at 6,000 characters and 120 seconds. Switching the visual step or withdrawing a tutor answer unmounts its playback control and cancels its session. Narration and dictation share one active browser session. The text remains available throughout.

Support depends on installed browser language data and local voices. The application asks the browser for microphone access only when the learner starts dictation. Browser API availability varies by device. See [on-device recognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/processLocally) and [speech utterances](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance).

Physical microphone and speaker verification, character artwork and motion, generation accounting for a future server provider, and educational podcasts remain open. The browser adapter produces device playback without a persisted audio asset. Phase 3L and Phase 3M remain pending.

## Verification

ESLint and the production Next.js build including TypeScript passed. The signed tutor Chromium scenario passed in 23.0 seconds with exit code 0. It used synthetic browser speech events and the real application gateway and worker. It verified opt-in activation, cancellation, editing and confirming a transcript separately from asking, and playback status driven by utterance start. [Transcript review screenshot](phase-3k-screenshots/tutor-transcript-review.png)

Astryx Core could not be downloaded. The controls use the existing workspace form and button treatments.
