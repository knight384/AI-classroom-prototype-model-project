# Flashcards and scheduler guide

## Manual flashcards

Open **Flashcards** in the signed-in workspace. Create or select a private deck. Use **Add a card** to create a question and answer, a cloze deletion, or a formula card. Cloze prompts contain exactly one literal `[...]` blank. Formula cards display plain text, including mathematical symbols. Use **Reveal answer** to check your recall. The deck search matches type, prompt and answer text.

Card updates check the saved revision. If another tab edits or deletes a card, reload the list and review the newer version before retrying. Exact duplicate content is rejected within the same deck. A deck can contain up to 100 active manual cards. Deleting a deck removes its cards and clears their text. Minimal command receipts prevent a retry from recreating a deleted card. Existing deck name and receipt limits still apply.

## Scheduler evaluation

The current workspace is for manual flashcards. Due dates, recall ratings and retention estimates require the next scheduling implementation. The official `fsrs` 6.3.4 release is an MIT-licensed candidate and declares Python 3.10 or later. Its default enables fuzzing, so deterministic verification requires disabling fuzzing and supplying explicit UTC review times. Use a project lockfile pin when the scheduler is wired into the review transaction. [PyPI release](https://pypi.org/project/fsrs/6.3.4/) · [Upstream configuration](https://github.com/open-spaced-repetition/py-fsrs)

Persist immutable review events alongside versioned scheduling state. Compute learner-local due-day views separately from UTC scheduling. A substantive content edit must reset the current schedule while preserving the distinction between historical recall and current content. Self-rated recall stays separate from authoritative classroom assessment and misconception evidence.

The isolated installation probe for fsrs 6.3.4 failed because this Windows environment could not resolve pypi.org (DNS error 11001). The project dependency lock is unchanged and scheduler execution is unverified.

## Review generated drafts

Choose **Generate flashcard drafts** in a private deck, then select a supported reviewed topic or a completed lesson you own. Drafts are stored privately and remain outside the deck until acceptance. Edit the draft fields before accepting. Use **Reject draft** to discard it. Accepted cards show the origin type and excerpt number. Learner self-ratings and scheduler state remain future work.

Choose **Private study document** and enter search terms to generate from matching extracted passages. Drafts and accepted cards link to the cited document page. Removing the selected document withdraws generated cards and drafts from future visits. Cards you created by hand remain available.

At the document-generation checkpoint, an independent Windows DNS probe for pypi.org again returned "No such host is known" (exit 1). FSRS 6.3.4 remains a candidate. No dependency or scheduler was added.

Choose **Verified assessment mistake** to review an actual incorrect answer from a completed owned lesson. **Tentative misconception** also uses an unresolved Tracker observation tied to that question. Tracker observations are inferences from stored assessment evidence. Accepted cards label the source type. Clearing learning memory withdraws these cards and their drafts. Cards you created by hand remain available.
