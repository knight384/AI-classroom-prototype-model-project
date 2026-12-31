# Speech lifecycle and cancellation safeguards

One live closure and timeout per page. Start cancels prior work. Invalidation precedes native abort so late results, start, pause, end and errors cannot advance another session. Finalization detaches voice-change and utterance handlers. Cancellation during preparation and pause is allowed. The 30 s recording and 120 s speech caps prevent indefinite holds. Visibility loss, pagehide, unmount, pathname change, settings or guide changes and session withdrawal stop active playback. Local controls do not cancel accepted server generation.

No cross-device exclusivity claim. Native cancellation concerns the browser synthesis queue. No stored audio, perpetual timer or background playback service. Verify platform pause, focus recovery and cancellation physically before release.
