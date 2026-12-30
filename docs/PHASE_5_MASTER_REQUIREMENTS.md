# Phase 5 — Anime-powered adaptive AI classroom

## Entry and exit

This is a planning checkpoint. Begin 5A only after the owner reviews this plan and approves the merge of the Phase 4 engineering checkpoint. Confirm the merge before creating the development branch. From a clean synchronized main, create feature/phase-5-ui-ux-excellence. Do not branch from the Phase 4 tip. Begin with [5A research](PHASE_5_DESIGN_RESEARCH_PLAN.md) and [selective skill use](PHASE_5_SKILL_SELECTION_PLAN.md). Require an evidence-backed backlog before redesign. Follow the [roadmap](PHASE_5_IMPLEMENTATION_ROADMAP.md) and [acceptance matrix](PHASE_5_ACCEPTANCE_CRITERIA.md). Deliver engineering evidence, then return [all deferred decisions](DEFERRED_VERIFICATION_REGISTER.md) to Phase 4. Production and pilot remain NO-GO.

## Core teaching experience

The selected AI tutor shapes how learners encounter explanations, ask questions and recover from errors across the classroom, study library and revision tools. Support one-tutor and four-role experiences within a premium white-and-red light/dark design. An original anime portrait is one representation of the same teaching identity. Preserve the teaching choices in text-only mode. No new media or application work is approved at this checkpoint.

| Question | Authoritative specification |
|---|---|
| What can learners choose and do? | [CT01–CT05, provisional cast and eight modes](PHASE_5_CHARACTER_TUTOR_REQUIREMENTS.md) |
| How does a learner move between tasks? | [J1–J7 journeys](PHASE_5_CHARACTER_TUTOR_USER_JOURNEYS.md) |
| Which layer owns state and permissions? | [Character architecture](PHASE_5_CHARACTER_ARCHITECTURE.md) |
| When is advanced rendering justified? | [Technology comparison and experiments](PHASE_5_ANIMATION_TECHNOLOGY_RESEARCH_PLAN.md) |
| What can ship in a character pack? | [Provenance and licensing gates](PHASE_5_ASSET_AND_LICENSING_POLICY.md) |
| How are the requirements checked? | [T01–T12 verification plan](PHASE_5_CHARACTER_TUTOR_TEST_PLAN.md) |

Keep the functional scope required even if a rendering tier is rejected. Any unimplemented mode must remain visibly unavailable and tracked as open. Flag gaps in the existing educational services for separate design review. Never simulate a completed capability.

## Product principles

A returning learner should be able to find the next real task, understand why it matters, resume without losing work and distinguish an agent suggestion from a graded result. Prioritize reading, recall and recovery. Use an original white-and-red identity, legible dark surfaces and restrained hierarchy. Reserve prominent red for deliberate emphasis. Pair danger states with explicit labels and icons. Avoid decorative metric grids, fabricated activity, gratuitous gradients and motion that competes with reading.

## Architecture and trust

- Keep Next.js and the existing authenticated same-origin gateway. Build on the current React, TypeScript and Tailwind components. Centralize theme tokens, semantic controls, focus and status patterns. Keep domain-specific controls near their feature. Preserve route URLs, return paths and generated API bindings.
- Keep FastAPI, Supabase identity, Gemini abstraction, LangGraph, SQLite and PostgreSQL. Preserve durable interrupts and checkpoints, leased jobs, owner checks, memory epochs, withdrawal reconciliation and command idempotency. One graph worker per database. No cosmetic backend rewrites.
- Treat server data as authoritative. Keep local state for presentation and unsaved input. Restore pending commands after refresh without replaying mutations. Prevent older responses from overwriting later selections. Clear private state on account changes. Render untrusted text safely and never log document content, credentials or learner answers.
- Preserve Teacher first, parallel Quiz Master and Classmate, joined assessment and Tracker feedback. Keep answer keys, hidden instructions and internal state out of client payloads. Distinguish confirmed mistakes, tentative memory and self-rated FSRS recall. Preserve server timing and deterministic scoring.
- Keep a text-first alternative to character, whiteboard and narration flows. No implicit recording or cloud speech fallback. Avoid additional dependencies unless a measured gap justifies review. Continue security and dependency checks per slice.

## Scope limits

Synthetic accounts and data only. No deployment, paid services, unapproved installation, real users, external image analysis, automatic publication or merge. Video remains deferred. Podcasts and OCR expansion await explicit decisions. Keep Medimate and Foodflow untouched. No Docker restart or global cleanup.

## 5G.2 owner revision

Support entire verified named rosters across owner-approved seasons, without a fixed roster size. Both proposed anime collections remain inactive. See the [roster verification plan](phase-5g2/04_AUTHORIZED_ANIME_COLLECTION_INTEGRATION_PLAN.md).
