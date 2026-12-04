# Classroom experience

## Navigation and student journey

- **Sign in** through Supabase. If the session expires while answering, preserve in-page selections while reauthenticating when feasible, then fetch the latest lesson state.
- **Choose a topic** from the reviewed catalog. Show recent lessons with Resume or View results actions. A new learner can start without memory.
- **Lesson** shows the Teacher explanation, then Classmate questions with associated Teacher replies. Use a predictable reading order. During generation show the actual stage and a short status update.
- **Quiz** displays three labeled radio groups. Keep the submit control understandable when incomplete. On submit, focus the first missing group and preserve selections. Disable repeated submits while awaiting the acknowledgment.
- **Results** show score and per-question feedback. For a miss, use tentative language such as “This choice may reflect…” and explain the principle. Show when the score is available but further feedback could not be generated.
- **Memory** lists relevant evidence and exposes Clear learning memory with a confirmation that describes which data is cleared. Report when old observations are disabled and when cleanup finishes.

## Layout and states

Use a centered reading column with a modest header and clear navigation. On mobile use a single column and let the quiz scroll naturally. Use role labels and typography to distinguish Teacher, Classmate and Tracker. Preserve context on reload by requesting lesson status. Use temporary in-page quiz selection state before submission. The accepted server submission is the durable record.

Handle empty catalog, empty history, first lesson, long generation, retryable failure, expired quiz, duplicate tab, accepted submission, and completed or partial feedback. Link retry actions to what the service can actually retry. Provide keyboard focus indicators, labeled groups, text equivalents for correctness, reduced motion, responsive reflow, and polite status announcements without reading each polling tick. Target WCAG 2.2 AA and test key flows with keyboard and screen readers. [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/).


## Phase 3A authentication

The Phase 3A slice provides /auth/login, /auth/register, /auth/forgot, /auth/reset and /account. Forms use accessible names, keyboard focus, password visibility, pending and feedback states. The account page includes sign-out and distinguishes inactive, expired or unavailable access. Registration is closed by default and configuration-required pages remain usable without credentials.


## Phase 3C classroom API

Phase 3C exposes typed client operations and polling for future screens. Use the real lifecycle state, present scores only as provided, show expired and recovery actions, and stop polling on actionable or terminal states. The classroom interface remains Phase 3D work.


## Phase 3D classroom workspace

The protected dashboard links to real recent lessons and reviewed topics. The classroom route shows a safe practice preview and aggregate completed scores. Full assessment interaction remains Phase 3E. See the [design system](DESIGN_SYSTEM.md).

## Phase 3E assessment experience

The lesson reader shows accessible radio groups, question navigation, actual answered progress and a final confirmation. It presents processing after durable acceptance and reads scores and feedback from completed lesson projections.

## Phase 3F history and memory

History counts completed practice from loaded rows. Memory shows tentative observations and distinguishes pending and complete checkpoint cleanup.
