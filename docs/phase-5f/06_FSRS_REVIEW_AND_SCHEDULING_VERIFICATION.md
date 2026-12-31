# FSRS and review

Start spaced review from an owned deck. The session shows the current question, then the answer on explicit activation. Rate Again, Hard, Good or Easy. Only the accepted response advances the session count and displays the next due time. Reloading starts a new local progress count. A failed acknowledgment retains retry guidance.

The repository retains FSRS 6.3.4 with fuzzing off, UTC timestamps and owner-scoped idempotency. Substantive edits reset the current schedule and leave previous revision history intact. The new test drives the actual review repository with an injected UTC clock through New York midnight, spring-forward and fall-back boundaries. It checks replay equality, projected calendar dates and due status one second before and exactly at the due instant. Recall is self-reported.
