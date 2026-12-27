# 16 · Traceability and regression gates

Join by [finding](15_PRIORITIZED_UI_UX_IMPROVEMENT_BACKLOG.md) and [journey](03_LEARNER_USER_JOURNEYS_AND_INTERACTION_AUDIT.md). Component stems resolve under 01. S references are optional design inputs only. C means [character contract](../PHASE_5_CHARACTER_ARCHITECTURE.md). Roadmap windows are proposals pending 5A.4.

| ID | Source | Journey | DeepTutor / character dependency | Skill | Window | Acceptance and regression |
|---|---|---|---|---|---|---|
| F01 | shell, visual-workspace, exam-goals, study-home | J02 J03 J13 J15 | None | fixing-accessibility | 5B/5H | No page overflow or lost actions. Repeat 320, zoom and text enlargement |
| F02 | globals.css .field | J01 J09 J15 | None | better-ui | 5B | Required edges ≥3:1 in both themes. Retest focus and errors |
| F03 | exam-goals | J15 | None | fixing-accessibility | 5F | Keyboard user identifies missing topic or day and saves once |
| F04 | visual-workspace | J13 | C narration | Native | 5E | Step reachable before generation. Retest pan, annotation and narration |
| F05 | study-home | J02 J03 | S100 reference | better-ui | 5C | Empty and returning state have correct first action and matching lesson ID |
| F06 | shell | J17 | S101 reference | better-ui | 5C | Collapsed names unique. Escape restores focus. Theme survives refresh |
| F07 | tutor-workspace | J10 J11 | S096 and S078 / C | Native | 5E/5G.3 | Explicit creation once. Reject withdrawn citation. Return to same turn |
| F08 | assessment, lesson-reader | J06 J08 J18 | C assessment isolation | Native | 5D | Refresh before and after accept. One receipt and no early keys |
| F09 | auth-form, study-library | J01 J09 | None | fixing-accessibility | 5B/5H | Named errors and 24px targets or recorded exception |
| F10 | content, assessment-results | J04 J05 J07 | S093 / C | Native | 5G.1–5G.7 | Switch preserves evidence and answers. Static and text fallback |
| F11 | notes-workspace, learning-memory | J12 J16 | S102 and S065 | Native | 5E/5F | Withdraw source and clear memory without destroying independent work |
| F12 | deck-review, revision-summary, mock-exams | J14 J15 | S073 reference | Native | 5F | FSRS rating never resolves a misconception. Recover attempt by server time |
| F13 | app/page.tsx | J01 | None | better-ui | 5C | Connected and unavailable states remain distinguishable |

5I repeats the full acceptance matrix, synthetic visual comparisons and existing regression gates. No finding authorizes new APIs, asset transfer or release.
