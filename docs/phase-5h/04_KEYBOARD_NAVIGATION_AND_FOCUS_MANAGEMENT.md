# 04 Keyboard Navigation And Focus Management

Use Tab from page entry to reach skip navigation, Enter to move to main, then open the guide. The initial title receives focus so the learner hears context before search. Paging now moves to the first new radio even when Next disables. Escape restores the launcher. The new design-system test exercises the enlarged picker. Chrome and Edge also exercised tap, Escape, return and landscape Enter.

Signed visuals verifies keyboard step changes. Timed navigation now focuses the new legend after render. Submission Escape returns to the trigger. No custom global key interception. Still check reverse traversal, target spacing around compact controls, sticky regions and visible focus when the OS keyboard covers part of the viewport.

## Final 5H review · PR 50 baseline

While pressing Save on WebKit 27.2 the account summary lost focus to body before click. The old blur handler closed the disclosure. The trace had no save POST. The workspace now checks actual pointerdown and focusin destinations outside the disclosure and unregisters both handlers on unmount. In the corrected trace the internal click reaches the open panel. A signed Chromium test simulates this ordering and checks outside dismissal. Escape still returns to the account summary.

The nested reset dialog starts on Cancel. Its Escape stays inside the disclosure and returns to Reset. Confirm stages defaults only. The guide picker restricts Apply to a visible radio on the current result page. In Chromium a populated native search field consumes the first Escape to clear its value. A second Escape closes the modal and restores focus.
