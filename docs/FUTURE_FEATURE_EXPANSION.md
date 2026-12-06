# Future feature expansion

## Educational video generation

The project owner explicitly deferred educational video generation from Phases 3J and 3M. The production pipeline, migrations, rendering jobs, FFmpeg integration, private media storage, encoding, video library and playback remain unimplemented and unverified. Phase 3 navigation exposes the visual workspace.

Retained implementation includes validated scene contracts, durable source-bound visual generation, the signed storyboard endpoint, transcripts, WebVTT, tests and the existing renderer feasibility research. The Windows probe encoded 48 frames from a reviewed Ohm's law graph into a silent 640 × 360 VP9 WebM. The decoded frame at three seconds matched across two local encodes. This was a feasibility exercise outside the Git repository. See the [Phase 3J report](PHASE_3J_REPORT.md).

When authorized, implement owned and idempotent media commands, separate bounded rendering capacity, lease-fenced publication, source-deletion invalidation, private storage and authorized playback and range requests. Verify actual rendering, accessibility, captions, retention, quotas, interruption, retry, cleanup, cross-account isolation and runtime portability.

## Original pipeline scope

The requirements below are retained as future work.

### Educational video pipeline

Implement:

Teacher explanation
→ validated storyboard
→ structured scenes
→ deterministic animation
→ optional narration
→ captions and transcript
→ video composition
→ private educational resource.

Use durable background jobs.

Evaluate Remotion, FFmpeg and controlled Manim templates.

Choose the simplest suitable implementation.

Do not require every candidate dependency.

Do not use unrestricted text-to-video generation as a mandatory dependency.

### Video interface

Implement:

- Private video library.
- Video-generation requests.
- Actual processing states.
- Authorized playback.
- Playback controls.
- Captions.
- Transcript.
- Lesson associations.
- Safe regeneration controls.
- Resource deletion.

Distinguish silent educational animations from narrated videos.

Do not display fake generated videos.

### Processing and security limits

Enforce:

- Maximum video duration.
- Maximum scene count.
- Rendering deadlines.
- Output-size limits.
- Storage quotas.
- Concurrent rendering limits.
- Provider budgets.
- Safe temporary-file cleanup.

Isolate media processing.

Prevent arbitrary code execution and unsafe file access.

Ensure expensive rendering cannot indefinitely block classroom jobs.

