# Speech synthesis and playback implementation

Use Account menu → Narration for device, speed, volume or disabling read-aloud. A Read control starts one passage, never autoplay. Stop cancels the local handle. Use the same Read button again to replay visible text after completion or cancellation. Pause and resume are confirmed by native events. If the platform lacks support or fails, stop or use the written passage. Some engines ignore settings or omit events.

Limit 6000 characters and 120 seconds including pauses. No truncation of longer passages and no chunk queue. Read plain text, preserving punctuation, notation and units. Symbol pronunciation and abbreviations vary by device. Inspect formulas and follow on-screen citations for accuracy. No untrusted SSML or control interpretation by application code.
