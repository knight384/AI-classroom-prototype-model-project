# T10 mandatory acceptance traceability

[Mandatory T10 plan](../PHASE_5_CHARACTER_TUTOR_TEST_PLAN.md) and [journey J7](../PHASE_5_CHARACTER_TUTOR_USER_JOURNEYS.md). Test sources in apps/web/tests. All browser voice behavior here uses deterministic events, not microphone or acoustic evidence.

| Requirement | Verification and disposition |
|---|---|
| Local synthesis, remote-only and unavailable voice, changing availability | integration/speech and tutor. Local enumeration, cloud exclusion, missing selected voice stops and unavailable text. Passed synthetic |
| Explicit start, completion, pause, resume, replay, stop, error and mute | speech checks preparation, observable events, profile values, error recovery and volume zero. Passed synthetic |
| Ownership and stale completion | Tutor switches between capture and narration. Speech replaces a pending guide and fires late start. The provider fences all callbacks with the same live flag. Verify native late end behavior physically |
| Recognition, unavailable model, denial, no device, stopping and review | tutor tests permission, language, no-speech, audio-capture error, unsupported recognition, editable confirmation and one separate send. Passed synthetic |
| Text-only, reduced motion, missing and revoked artwork | Existing T09, empty release and synthetic geometry. Waiting to explaining image verified on start, offline deny hook removed stills. No authorized portraits shipped |
| Document authorization | tutor active and queued deletion cases passed. DELETE response to observed invalidation 61 and 56 ms in signedAll. No reusable audio cache or cross-device guarantee |
| Session isolation | Existing signed guide reset and another-tab transcript removal, synthetic session-ended event, no prior audio handle on next page. Physical and remote propagation remain open |
| Protected examination | mock-exams uses a local voice fixture, verifies no active microphone or Read buttons, no premature output and playback of completed feedback only. Passed |
| Educational continuity | Signed classroom, decks, planner and tutor coverage. No POST on voice and guide changes in speech scenario. No change to grades, memory, review state or accepted commands |
| Timing and audio stream | Event-driven only. Native audio stream unavailable. No amplitude, phoneme timing or boundary precision claims. DV06 open |

Conditional engineering only. Do not accept physical J7, T10 device coverage, WCAG, live-service or performance gates from these results. See the [regression ledger](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) for full runs and failures.

The additional signed replacement case starts Teacher speech, replaces it with Classmate speech, checks one cancellation, navigates through the mobile drawer and checks a second cancellation, emits a stale start, plays a whiteboard step and measures one cancellation at sign-out. It passed after correcting the drawer interaction. This is local synthetic evidence only.

The final signed run observed source withdrawal 437 ms after the DELETE response for active narration and 67 ms for queued narration. These include Playwright observation of preview removal and cancellation. They are neither acoustic cutoff nor pure event-handler timings. Earlier signedAll samples were 61 and 56 ms. Retain this variation for 5I.
