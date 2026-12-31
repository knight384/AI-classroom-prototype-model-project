# Accessibility and responsive verification

The goal groups use labels, prerequisite descriptions, native field validation and a status next to Save. The signed scenario clears the weekdays, removes the last selected priority parent, restores it and submits twice by keyboard. A separate failure and empty-list scenario keeps a typed title, retries and checks page width at 320 CSS pixels with 125% root text and reduced motion.

The review scenario enters via keyboard, verifies the answer is absent from the review region before reveal, confirms focus on the answer heading, activates Good twice and counts a single request. The surrounding card editor continues to support manual inspection. The mock uses a labelled timer, numbered controls with saved indicators, text verdicts and topic totals. Native confirmation and focus behavior remain in place.

See the [signed capture manifest](SCREENSHOT_MANIFEST.md) for theme and state coverage. These are specific automated and visual checks. Full assistive-technology testing, complete keyboard traversal, independent accessibility assessment and physical devices remain open.
