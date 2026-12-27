# 15 · Delivery order

After owner approval close the 5A planning gate with an isolated measurement workstream before 5G.1. Preserve [master order](../PHASE_5_IMPLEMENTATION_ROADMAP.md) thereafter. Each row is a proposed Git checkpoint, not an existing commit. Split larger rows by control or route. API paths below are under apps/api, UI under apps/web/src. N means native, A fixing-accessibility, U better-ui, E emil-design-eng. Use 14 for conditional review.

| Checkpoint and prerequisite | Deliverable and source area | Lens and required exit test | Rollback and decision |
|---|---|---|---|
| E1 after 5A.4 review | experiments/retrieval and tests, independent scorer | N · oracle and denominator tests in 03 | Remove isolated files. O1 |
| E2 after E1 | experiments synthetic fixtures and baseline adapter | N · reviewed split, complete run accounting and repeatability | Retain frozen evidence, disable runner. O2 |
| E3 optional after E2 | offline BM25 challenger only | N · all 03 adoption gates | Keep lexical. O2, no UI dependency |
| 5G.1 after E2 or explicit hold on E2 | lib character registry and role composition | N · T01–02 parity before UI | Default role labels. O3 |
| 5B after 5G.1 | app/globals.css, components/ui and auth-form, F01 F02 F09 | A then U separately · 12 contrast and reflow | Revert individual primitive. O4 |
| 5G.2 after 5B | workspace picker and preview | A · T03 keyboard, reset and fallback | Disable chooser, retain role. O3 |
| 5C after 5G.2 | shell, study-home, root, account, F05 F06 F13 | U · correct resume and safe drawer | Restore prior navigation. No new reads without O5 |
| 5D after 5C | lesson-reader, assessment, F08 | N · double click, interruption, retest | Restore original view, preserve receipts |
| 5E after 5D | visual-workspace first, study-library, tutor-workspace and notes, F04 F07 F11 | A · V3 and 09 withdrawal races | Return to page links. O5 for anchors |
| 5F after 5E | exam-goals first, deck-review, mock-exams, history and memory, F03 F11 F12 | A · 10 replay, timing and day boundaries | Restore original clients, preserve schedules |
| 5G.3 after 5F | tutor and study mode binding | N · T04–05 source checks and examples | Disable unsupported modes. O5 |
| 5G.4 after 5G.3 | content and classroom speaker integration, F10 | N · T06–08 eight-mode integrity | Canonical transcript only. O3 |
| 5G.5 after 5G.4 | cleared stills and expressions | E · T09 and 13 budgets | Disable optional art. O6 |
| 5G.6 after 5G.5 | voice-controls and lib/voice | N · T10 actual event cancellation | Text fallback. Physical DV06 open |
| 5G.7 after 5G.6 | session preferences and restoration | N · T11 account race and revoked packs | Clear overrides. Sync outside scope |
| 5H after 5G.7 | all surfaces and tests | A · T12, full 12 matrix | Revert offending slice and recheck dependents |
| 5I after 5H | tests, evidence and handback | N · 16 complete dispositions | Hold handback on failed integrity. No release |

Any held dependency stays recorded as a gap. Never mark a disabled requirement passed. Use corrective commits in reverse dependency order. No resets, automatic merges, data deletion or new graph worker.
