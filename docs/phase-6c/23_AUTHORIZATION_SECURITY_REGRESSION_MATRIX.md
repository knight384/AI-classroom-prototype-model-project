# 23 Authorization Security Regression Matrix

## Operation-level evidence

Join each method and path in [02](02_RESOURCE_OWNERSHIP_AND_PERMISSION_MATRIX.md) to the family rows below. test_private_operations iterated all 75 protected pairs twice, once per engine. For each pair anonymous, invalid, expired and recovery-only returned 401, inactive returned 403, all private no-store. 750 response checks inside two pytest cases. No write payload required for these gate checks. Five health probes excluded. Do not count authentication rejection as object or payload validation.

| Family and actions | Positive and negative evidence in passing suites | Further evidence required |
|---|---|---|
| me, preferences, topics and reviewed visuals | test_auth and test_preferences, own scope, foreign preference scope, conflict, two-tab restore, shared content behind authentication | Live revocation during delayed requests |
| Lesson list, create, read, submit, retry | test_classroom_api forged owner, foreign get, submit, cursor and accepted replay. Classroom integration continuity | Foreign retry for every failure state |
| Memory read, clear, operation status | test_classroom_api foreign operation, test_jobs cleanup and replay, test_authorization concurrent markers and stale epoch | Independent graph fencing and restore reconciliation |
| Document upload, list, page, delete | test_study_documents foreign list, page and delete. test_authorization original and mixed pages. Signed account switch and withdrawal | Storage-provider copies and historical caches |
| Conversation list, create, detail, rename, turn, job and delete | test_private_operations separate markers, projection, seven forbidden fields, absent versus foreign rename and delete. test_study_documents denies foreign read, turns and turn jobs. test_tutor_jobs restart | All job and thread mismatches during account changes |
| Note create, list, detail, edit, export, delete and jobs | test_study_documents foreign list, detail, edit, export and delete. test_note_jobs foreign status and stale revision. Signed withdrawal | Exhaustive cancel and status interleavings |
| Visual jobs, list, detail, storyboard and delete | test_saved_visuals foreign library, get, storyboard and delete. test_visual_jobs source lifecycle and test_classroom_api foreign generation | Mixed parent swaps during publication |
| Deck list, create, rename and delete | test_private_operations same key across subjects, spoofed properties, separate projections and denial parity | Replayed removals around account disable |
| Card CRUD, generation, decisions, history, queue, rating and revision | test_decks, test_two_owners_sources_and_nested_cards and test_flashcard_generation mismatched parent and foreign decisions. test_classroom_api foreign queue and review. test_card_reviews scheduling | Complete draft slot and history permutation coverage |
| Goal list, create, plan, edit, remove, checklist create, read, complete, move, reschedule | test_classroom_api foreign list, plan, checklist, completion, move, edit and remove. Revision contention and signed exams | Cross-goal reschedule and swapped task permutations |
| Mock timing, list, start, read, answer and submit | test_mock_exams foreign list, attempt and record, timing property validation. Signed mock exams protect keys, clocks and receipts | Every timed and adjusted mode under simultaneous reauthentication |
| Worker-only admission through cleanup | test_lease_binding_and_inactive_writes, test_jobs and retention cases. Wrong owner, kind, lesson and generation, inactive publication, stale jobs | Multi-host and operator privilege proof |

Checks 1–2 and 7–12 are evidenced at the stated family and operation depth only. For every remaining applicable cell require a real owned success, foreign and absent parity, mismatched live parent, forbidden property, withdrawn source, paused stale worker, switched account and nested projection check. Do not infer full Cartesian coverage. No child ID for plain self settings, no lease on direct reads and no private ownership for shared topics. Unsupported range, whole-account export and restore endpoints are absent. The disposable pool case is in 14. Independent acceptance remains open.
