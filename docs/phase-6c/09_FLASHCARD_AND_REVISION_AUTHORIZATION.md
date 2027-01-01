# 09 Flashcard And Revision Authorization

FlashcardDeck.owner_id gates deck access. Each ManualCard is reached via its deck. A card UUID alone does not establish the parent. New tests attempt both swapped parents and foreign pairs. Both owners use the same command keys. Confirm non-disclosure before revision-conflict handling. A withdrawn title or content tombstone cannot be edited as a live card.

Generation batches bind owned sources to a deck. Review acceptance or rejection must target that batch and draft slot. Preserve duplicate detection, source withdrawal and replay constraints in card_generation.py. FSRS state and immutable ratings use owned card identity and revision. A substantive edit resets the appropriate schedule. Self-report cannot resolve an inferred classroom misconception. Test families include test_decks, test_flashcard_generation, test_card_reviews and test_classroom_api.
