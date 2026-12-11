# Flashcards and scheduler guide

## Manual flashcards

Open **Flashcards** in the signed-in workspace. Create or select a private deck. Use **Add a card** to create a question and answer, a cloze deletion, or a formula card. Cloze prompts contain exactly one literal `[...]` blank. Formula cards display plain text, including mathematical symbols. Use **Reveal answer** to check your recall. The deck search matches type, prompt and answer text.

Card updates check the saved revision. If another tab edits or deletes a card, reload the list and review the newer version before retrying. Exact duplicate content is rejected within the same deck. A deck can contain up to 100 active manual cards. Deleting a deck removes its cards and clears their text. Minimal command receipts prevent a retry from recreating a deleted card. Existing deck name and receipt limits still apply.

## Scheduler evaluation

The workspace supports manual cards, generated drafts and per-deck spaced review. FSRS 6.3.4 is pinned in the uv lockfile and uses the upstream defaults with fuzzing disabled. The service supplies explicit server UTC review timestamps. The official release is MIT-licensed and supports Python 3.10 or later. [PyPI release](https://pypi.org/project/fsrs/6.3.4/) · [Upstream configuration](https://github.com/open-spaced-repetition/py-fsrs)

Each review appends an event with the library state, rating, UTC review and due timestamps, and scheduler version. The learner time zone affects date display. A substantive edit starts a fresh schedule for the new card revision while retaining earlier review events for unchanged historical evidence. An identical edit preserves the schedule. Deleting a card or its deck, or withdrawing a source-derived card, erases dependent review events. Self-rated recall stays separate from authoritative classroom assessment and misconception evidence.

The earlier Windows installation probe failed with DNS error 11001. After network access was granted, `uv add fsrs==6.3.4` and `uv sync --locked` succeeded.

## Review generated drafts

Choose **Generate flashcard drafts** in a private deck, then select a supported reviewed topic or a completed lesson you own. Drafts are stored privately and remain outside the deck until acceptance. Edit the draft fields before accepting. Use **Reject draft** to discard it. Accepted cards show the origin type and excerpt number. Open **Spaced review** on a deck to see how many cards are due now. Start the session, reveal the answer and choose **Again**, **Hard**, **Good** or **Easy**. Refreshing the page reloads the persisted schedule.

Choose **Private study document** and enter search terms to generate from matching extracted passages. Drafts and accepted cards link to the cited document page. Removing the selected document withdraws generated cards and drafts from future visits. Cards you created by hand remain available.

At the document-generation checkpoint, an independent Windows DNS probe for pypi.org again returned "No such host is known" (exit 1). FSRS 6.3.4 remains a candidate. No dependency or scheduler was added.

Choose **Verified assessment mistake** to review an actual incorrect answer from a completed owned lesson. **Tentative misconception** also uses an unresolved Tracker observation tied to that question. Tracker observations are inferences from stored assessment evidence. Accepted cards label the source type. Clearing learning memory withdraws these cards and their drafts. Cards you created by hand remain available.

## Transfer manual cards

In an owned deck, choose **Import cards from CSV** or **Export manual cards**. The UTF-8 header is `kind,prompt,answer`. Supported kinds are `question`, `cloze` and `formula`. Quote fields containing commas, quotes or newlines and double embedded quotes. Keep files within 1 MiB and 100 rows. Prompts allow 500 characters and answers 1,800. A cloze prompt needs one `[...]`.

The importer validates the file before creating cards, skips matching content and saves each accepted row through the private card API. If a request fails, the workspace reports how many rows it saved. Reload and retry the file to skip saved matches. Export includes only manual card content. Identifiers, source-derived cards, review history and schedules stay in the platform. Formula-like cell prefixes are escaped with a leading apostrophe for spreadsheet safety and restored during import. Store downloaded study material privately.
