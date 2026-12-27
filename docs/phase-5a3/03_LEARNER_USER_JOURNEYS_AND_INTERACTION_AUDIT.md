# 03 · Learner journeys

B means some steps observed in this audit. S means traced in source only. Use [01](01_EXISTING_FRONTEND_INVENTORY.md) for component and handler names. Keyboard paths below are verification instructions unless explicitly observed.

| ID | Entry → action → effect and recovery | Friction and design response |
|---|---|---|
| J01 B | /auth/register → test signup or login → account. Forgot → recovery callback → reset. Expired reset offers new link | Sign-in exercised, signup and email delivery open. Link errors to affected fields |
| J02 B | /dashboard → recent Open lesson or View lesson → saved record. Empty → browse | Empty observed. Give returners a specific resume label before topics |
| J03 B | /classroom → choose Ohm's law → start → lesson ID → practice ready | Repeated Start lesson labels. Keep topic context and disable duplicate starts |
| J04 B | Lesson → Teacher explanation → assessment jump | Preserve rule and units while minimizing portrait |
| J05 B | Scroll to Classmate question and Teacher reply → assessment | Existing exchange is read-only. New live participation requires approval |
| J06 B | Practice ready → radio and numbered navigation → review → confirm → receipt → results | Only ready captured. Distinguish local answers from accepted submission |
| J07 S | Results → Tracker feedback → inspect correction and eligible retest | Show evidence beside advice, avoid presenting inference as fact |
| J08 S | History or recent link → same lesson → load authoritative state | Resume lesson, not guaranteed recovery of unsent choices |
| J09 B | /study → choose supported document → upload → poll → preview or resolve rejection | Picker observed. Preserve size and type guidance and explain duplicates |
| J10 B | /tutor → create conversation → choose ready sources → ask → reopen turn | Title first adds work. Offer question-first composition with explicit creation |
| J11 S | Source link → /study with document and page → inspect text → Back | Return focus to citation. Exact passage highlighting requires revision binding |
| J12 B | /notes → generate → review → edit learner section → save or export | Entry observed. Distinguish protected generated sections from editable text |
| J13 B | /visuals → reviewed topic → inspect circuit → step, annotate or reset | Diagram observed. Put board before optional generation. Warn before losing temporary annotations |
| J14 B | /flashcards → deck → due card → reveal → rate → next due | Empty entry observed. Keep self-ratings distinct from scored answers |
| J15 B | /exams → goal and days → plan → /exams/mock → attempt → saved answers → grade | Setup observed. Separate untimed work and server timer. State prerequisites |
| J16 B | /history → lesson evidence. /memory → inspect observations → confirm clear | Empty entries observed. Explain retained history and withdrawn recommendations |
| J17 S | Account menu → Theme → cookie → reload. Mobile Menu → Escape returns focus (observed) | Two account entry points. Clarify account versus preferences |
| J18 S | Interrupted lesson → refresh status → eligible retry or sign in with safe return → same ID | Avoid resubmitting on ambiguous outcomes. Announce recovery separately from failure |

For each future check use Tab to the named action, Enter or Space to activate, arrows for native choices and Escape for cancellable dialogs. Verify focus on first invalid field or returned trigger and reload by owner. Proposed character preview, switch and text-only flows belong to 07, outside the observed paths.
