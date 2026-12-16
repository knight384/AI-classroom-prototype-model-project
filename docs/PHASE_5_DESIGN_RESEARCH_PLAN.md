# Phase 5A design research plan

## Route census and journey

Reconcile this source-derived starting inventory with the merged Next.js route tree, layouts, redirects, error boundaries, loading states and overlays. It covers 15 page files including four auth modes. It is not a completed usability audit.

| Routes | Task and failure branches |
|---|---|
| /, /auth/login, /auth/register, /auth/forgot, /auth/reset, /account | Enter, recover access, handle missing configuration, invalid links, expiration, safe return and logout. |
| /dashboard, /history, /memory | Find real activity, resume, inspect tentative evidence and clear memory without losing classroom history. |
| /classroom, /classroom/[id] | Choose a topic, read, ask, answer, correct omissions, submit twice, recover processing, view result and retest. |
| /study, /tutor, /notes, /visuals | Upload, inspect processing and duplicates, cite a page, edit and export, navigate a diagram, withdraw its source and retry access as another synthetic owner. |
| /flashcards, /exams, /exams/mock | Review drafts, study due cards, revise goals, check off work, distinguish practice, resume a timed attempt, expire and inspect mistakes. |

For each task map entry, intent, decision, keyboard path, visible response, durable effect, interruption and return destination. Cover empty, populated, pending, validation, unavailable, denied, stale, retry and success where reachable. Mark inapplicable combinations with reasons. Include long words, long equations, dense explanations, narrow controls and both themes.

## Baseline protocol

Use the existing local signed synthetic fixtures. Record commit, fixture, browser version, operating system, zoom, device scale, theme, motion preference and viewport. Start with 1440×900, 768×1024, 390×844 and 320×640 CSS pixels. Check landscape, on-screen keyboard and 200% text resizing. Capture full-page context and focused details using stable UI signals. Never bypass the gateway to manufacture a result. Remove tokens, identifiers and personal data before retention. Link reviewed images by route/state/theme/viewport. Record blocked states honestly.

Measure steps to resume, submit and recover, keyboard order, contrast, unintended scrolling, text density, transfer size, interaction latency and layout shifts. Use repeated comparable runs and record variation. Agree performance limits before 5B. No real participants.

## Reference questions

Investigate Linear for fast navigation, Notion for document hierarchy, NotebookLM for moving from claim to source, Itsuki Study Club for study continuity, Retain for recall pacing and Duolingo for comprehensible feedback. Treat these as questions, not verified product findings. For each log a public source URL, date, task, observed trade-off, original adaptation and rejection reason where applicable. Do not reproduce protected layouts, branding, artwork or code. Record license and attribution for any separately approved reusable asset.

## Character research and 5A questions

The [Yen Press overview of Alya Sometimes Hides Her Feelings in Russian](https://yenpress.com/titles/9781975347857-alya-sometimes-hides-her-feelings-in-russian-vol-1) contrasts academic diligence with a more relaxed peer. Test whether a precise rule followed by a casual analogy lowers the barrier to asking for help. Make encouragement explicit. Avoid teasing, concealed sentiment, language gimmicks and recognizable styling.

The [Kadokawa overview of Classroom of the Elite](https://kadokawa-anime.com/titles/entry-180.html) describes competition under constrained school incentives. Explore the reasoning behind choosing a method, working within an exam clock and comparing strategies. Reject social ranking, manipulation and pressure. These are hypotheses drawn from publisher summaries, with no claim of measured learning impact.

Compare one constant synthetic explanation in the seven [teaching styles](PHASE_5_CHARACTER_TUTOR_REQUIREMENTS.md). Record whether each offers an identifiable next step without changing facts. Walk [J1–J7](PHASE_5_CHARACTER_TUTOR_USER_JOURNEYS.md) against the existing interface. Distinguish missing features from existing friction. Compare role clarity in monochrome text, quiet portrait and active narration. Record obstruction of reading, source navigation, cancellation, focus restoration and timed work. Use synthetic walkthroughs only. Defer participant research to authorized review.

Deliver a capability map covering every mode, a state diagram for role versus character versus utterance lifetime, preference retention options, an asset clearance ledger and the [rendering feasibility decision](PHASE_5_ANIMATION_TECHNOLOGY_RESEARCH_PLAN.md). Identify which controls need new service support before 5G.1. No character drawings, dependencies or renderer prototypes during this planning checkpoint.

## Prioritization

Each issue needs a reproducible path, evidence, impact, affected states, proposed change, test, effort and owning slice. P0 covers disclosure, lost work and incorrect outcomes. P1 covers blocked tasks or inaccessible controls. P2 covers recurring friction. P3 covers polish. Rank within priority by reach and recovery cost. Escalate P0 immediately. Review the journey map, unresolved coverage and backlog before changing shared components.
