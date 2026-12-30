# Character architecture decision proposal

## Separate role, identity and evidence

Keep Teacher, Classmate, Quiz Master and Tracker as the authoritative roles. A selected identity supplies presentation only. Existing services produce authorized views. A pure adapter combines those views with safe preferences and a reviewed registry. Renderers consume presentation data. A character cannot initiate network calls, grade, invoke tools, authorize access or write memory.

| Boundary | Proposed fields and validation | Lifetime |
|---|---|---|
| Pack registry | Stable pack ID, schema version, immutable release version, locale, supported roles, profile IDs, fallback ID and approved manifest digest. Reject duplicates, cycles and unknown versions. | Build-time allowlist with revocation check before use |
| Teaching profile | Enumerated structure, tone, prompt cadence, default depth and concise approved interface phrases. No user templates or arbitrary instructions. | Versioned with pack |
| Selection | Preferred tutor, optional mapping by canonical role, depth, pace, audio opt-in and motion setting. Validate enums and availability. | Session first, private persistence only after design review |
| Turn presentation | Stable turn reference, canonical role, visible character label, trusted status and existing authorized content and citation view. | Derived on render. Do not duplicate evidence in the pack or browser storage |
| Expression | Neutral, listening, waiting, explaining, questioning, feedback and unavailable. Playback is a separate channel. | Ephemeral per active view and interaction |
| Renderer | Resolve approved asset ID to static or enhanced surface. Accept state changes, stop and dispose. | Lazy mount and cancel on unmount, withdrawal or session change |
| Audio adapter | Capability, utterance ID, start, active, pause where supported, end, cancellation, failure and optional timed cues. | One playback owner. Reject stale events by session and utterance generation |

## Composition and recovery

1. Audit current AgentRole and AgentPortrait in [workspace content](../apps/web/src/components/workspace/content.tsx), [voice controls](../apps/web/src/components/workspace/voice-controls.tsx), [VoiceProvider](../apps/web/src/lib/voice.ts) and [tutor workspace](../apps/web/src/components/workspace/tutor-workspace.tsx). Retain these seams. Map role names explicitly and keep learner messages separate.
2. Resolve disabled or inaccessible media to text first. Otherwise use a valid role override, then compatible preferred tutor, then role default, then plain labeled text. Never silently substitute another voice. Preserve role labels when one identity covers multiple roles.
3. Let learners change presentation in place. Retain the same lesson, thread, answer draft, attempt, pending receipt and scroll anchor. Cancel ongoing audio, invalidate callbacks and update the visible label. Explain that earlier turns can be restyled. Never alter stored authorship or replay a command to change appearance.
4. Keep selection in the authenticated session initially. Clear pending writes and private state on logout or account change. Before 5G.2 define what persists. At 5G.7 evaluate an existing owner-scoped preference store. If absent, seek review for a minimal versioned preference contract with conflict detection, validation, reset, export and deletion. No unscoped browser cache or inference from lesson records. Durable lesson resume remains independent of preference persistence.
5. Keep Teacher first, Quiz Master and Classmate parallel and joined, assessment acceptance atomic and Tracker outcomes server-backed. Group Discussion can display authorized contributions in sequence. Never fabricate another agent response. Exactly one graph worker per database.

## Teaching and source safety

Use the existing [tutor contract](../apps/api/classroom/tutor_contracts.py). A TutorQuestion carries a question of up to 500 characters and at most five document references at this checkpoint. Do not append hidden style directives, silently truncate, or invent chapter, note or personality fields. Keep the learner's explicit request visible. First support style via scaffolding, pacing, headings and example selection around unchanged content. If deeper generation controls are needed, review an allowlisted server option separately, version it in idempotency checks and evaluate factual parity before use.

Authorize every source server-side before generation and at fenced publication. Apply owner, readiness, deletion and memory epoch rules where relevant. Isolate excerpts as untrusted data. Reject injected instructions, unknown citations, executable content and cross-owner references. Preserve question provenance, page, offset and supporting text through existing authorized views. Distinguish unsupported claims and label independent examples. On withdrawal stop audio, remove dependent previews, invalidate in-flight presentation and refetch authoritative availability. Preserve independent learner work under existing deletion rules.

## State and permissions

Listening requires an explicitly active microphone. Waiting requires a pending request. Explaining or questioning follows a visible turn. Feedback follows actual assessment evidence. Never infer correctness from an animation. Speaking requires active playback. Terminal events reset the mouth and release resources. Text, focus and status remain usable during load, failure and fallback. Expose meaningful state changes once to assistive technology. Never announce every frame.

Use the [asset policy](PHASE_5_ASSET_AND_LICENSING_POLICY.md) and [renderer evaluation](PHASE_5_ANIMATION_TECHNOLOGY_RESEARCH_PLAN.md). No new graph node, schema migration, provider, renderer or endpoint is approved by this proposal.

## 5G.2 owner revision

The backend release manifest owns collection and character keys. The session picker consumes a generated public projection. No new educational engine. See the [roster verification plan](phase-5g2/04_AUTHORIZED_ANIME_COLLECTION_INTEGRATION_PLAN.md).
