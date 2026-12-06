# Phase 3L report

## Private deck foundation

Migration 0017 adds private flashcard decks. The signed same-origin gateway exposes create, list, rename and delete. Create commands are idempotent within a learner and reject reuse with a different payload. Creation is serialized through the existing owner-scoped write transaction. Deletion clears the saved title and retains the receipt required to prevent recreation. Each learner can have 20 active decks and 200 creation receipts. All list and mutation queries derive ownership from verified authentication.

The signed test covers invalid access, concurrent create replay, changed-payload rejection, ownership of list and mutations, title changes, deletion and replay after deletion. SQLite deck and migration tests passed three cases with two PostgreSQL variants skipped, exit 0.

This checkpoint exposes the deck API. The learner management UI, card schemas and storage, scheduling, AI generation, study planning, and mock examinations remain pending. The next implementation slice is typed manual cards in owned decks, with private learner-facing deck and card controls.

With disposable PostgreSQL enabled, all five targeted signed deck and migration tests passed in 16.04 seconds (exit 0). The production frontend build including TypeScript and ESLint passed. The focused signed Chromium gateway scenario passed in 15.2 seconds (exit 0) and exercised signed-out rejection, foreign Origin rejection, replay, rename, deletion and replay after deletion.

PR #21 merged the private deck API at 7c98215eb36d66f75764f5334765b72609f21803. Both pre-merge runs passed, and the post-merge run verified 241 backend, 23 standalone Chromium and six integrated scenarios, plus frontend and contract checks. [Foundation run](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47673427302)
