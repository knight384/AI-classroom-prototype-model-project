# 07 · Teaching characters without changing agent authority

Follow the [existing architecture](../PHASE_5_CHARACTER_ARCHITECTURE.md). DeepTutor PersonaService (S053) couples saved presets to instructions. Its resolution precedence (S055) suggests explicit overrides. PersonaPicker (S093) supplies selection and apply patterns. Partner (S056–061) suggests continuity between turns. Retain neither account YAML, prompt composition, shared partner state nor remote actions. S090 conversation events inform pending and recovery states only. Keep local authenticated receipt polling, LangGraph and four canonical agents.

## Proposed registry v1

| Stable ID | Display | Eligible presentation | Depth / pace / tone | Interaction |
|---|---|---|---|---|
| nera-vale | Nera Vale | Teacher default | standard / measured / precise | definition, rule, unit check |
| tavi-reed | Tavi Reed | Classmate default | brief / normal / casual | analogy and limits |
| oren-pike | Oren Pike | Teacher alternate | extended / measured / analytical | compare strategies |
| luma-crest | Luma Crest | Teacher alternate | standard / measured / reassuring | one hint at a time |
| kit-fen | Kit Fen | Classmate alternate | brief / normal / playful | optional prediction |
| sera-holt | Sera Holt | Quiz Master default | brief / normal / disciplined | instructions and released feedback |
| ivo-dune | Ivo Dune | Tracker default | standard / measured / calm | evidence summary and reflection |

Alternate assignments are proposals. Validate closed records containing schema version, unique ID, display label, role allowlist, registered portrait key, accessible text label, depth, pace, tone and interaction key from the table. Reject unknown fields, URLs, prompt text, duplicated defaults and invalid role pairs. Require a default per role. Invalid catalog falls back to canonical text. Only original rights-recorded assets. Learners can choose compatible characters and approved depth and pacing presets. Tone and interaction are fixed by profile. Pace controls reveal steps, never exam clocks. Depth selects already available elaboration without removing qualifications.

## Lifecycle

Use a labelled radio group with preview, Apply, Cancel and Restore default. Pending choice stays local. Resolve valid session override before role default. Omission preserves choice, reset clears it. Scope in memory to authenticated owner and session. Clear on logout or switch. No cross-device persistence by default. A future synced preference needs an owner-only versioned read/write, revision conflict reload, explicit opt-in and deletion. Never put identity into a graph thread key or resubmit an answer on switch.

Keep AgentPortrait adjacent to visible role and name. Allow idle, listening, thinking, speaking, paused and unavailable. Drive speaking only from active utterance events with matching session and generation. Cancel playback and invalidate late cues on switch. Retain text, source links, current turn, focus, progress and accepted receipts. Use static reduced motion, decorative portrait hidden from assistive technology, polite state changes and keyboard controls. Unsupported audio leaves complete text.

Existing TutorQuestion has no personality field. Never splice directives into learner text. Proposed generation changes require separate server contract review, validated profile ID/version, command fingerprint, bounded style templates, fixed evidence and factual parity tests. Freeze accepted turn settings during retries. Prohibit assessment hints, altered scoring, role switching by prompts or profile-dependent access. See [V4](13_INTEGRATION_ACCEPTANCE_TEST_PLAN.md).
