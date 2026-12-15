# Phase 5 — UI/UX excellence

## Entry and exit

The owner authorized planning now and UI work after the Phase 4 engineering checkpoint is reviewed and merged with owner approval. From a clean synchronized main, create feature/phase-5-ui-ux-excellence. Do not branch from the Phase 4 tip. Begin with [5A research](PHASE_5_DESIGN_RESEARCH_PLAN.md) and [selective skill use](PHASE_5_SKILL_SELECTION_PLAN.md). Require an evidence-backed backlog before redesign. Follow the [roadmap](PHASE_5_IMPLEMENTATION_ROADMAP.md) and [acceptance matrix](PHASE_5_ACCEPTANCE_CRITERIA.md). Deliver engineering evidence, then return [all deferred decisions](DEFERRED_VERIFICATION_REGISTER.md) to Phase 4. Production and pilot remain NO-GO.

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
