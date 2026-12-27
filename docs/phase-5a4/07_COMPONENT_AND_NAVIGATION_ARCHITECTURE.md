# 07 · Navigation and migration map

Retain [WorkspaceShell](../../apps/web/src/components/workspace/shell.tsx), skip link, responsive drawer and focus return. Keep route ownership and native links. Use one current location, account disclosure for preferences, Account for identity. Shared primitives own visual and keyboard states. Route adapters own authorized data and retries. No page rewrite before matching baseline capture.

| Existing route | Migration and authoritative content |
|---|---|
| / | Compact connection status with primary sign-in |
| /auth/login | Preserve safe return and generic credential failure |
| /auth/register | Keep gated test registration and field guidance |
| /auth/forgot | Neutral request acknowledgment |
| /auth/reset | Distinguish expired recovery from valid password entry |
| /account | Identity, logout and return to workspace |
| /dashboard | Compose the priority list below from approved reads |
| /classroom | Search reviewed topics and start once |
| /classroom/[id] | Preserve authorized lesson, question focus, receipts and retry |
| /study | Library, processing, selected page and upload |
| /tutor | Conversation history, guide and evidence return |
| /notes | Revision-safe editing and export |
| /visuals | Board first, management second |
| /flashcards | Deck selection, due queue, draft decisions |
| /exams | Goal prerequisites, schedule and missed tasks |
| /exams/mock | Timed entry, saved attempts and released review |
| /history | Recent work, practice summary and lesson links |
| /memory | Evidence, uncertainty and confirmed clearing |

Retain auth callback and classroom gateway as handlers only. No new settings or character URL. Compare [route inventory](../phase-5a3/01_EXISTING_FRONTEND_INVENTORY.md).

## Dashboard priority

One Continue learning action targets the most recent resumable authorized lesson. List other active lessons once. If none, invite topic choice. Offer a compact guide selector with accessible preview. Follow with scheduled revision, due flashcards, saved examination tasks, recent available materials and history. Use actual due counts and completed task fractions with named denominators. Reuse existing reads only if complete and bounded. When counts or recency cannot be established show a destination link, never infer a total from a page. Defer secondary reads until visible. Fail each section independently. Hide private text on session change. Never replace a failed request with zero progress.
