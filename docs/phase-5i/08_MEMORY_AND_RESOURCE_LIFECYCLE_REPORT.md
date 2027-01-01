# 08 Memory And Resource Lifecycle Report

## Document and navigation lifetimes

Two signed synthetic journeys run before and after the dialog correction. Use work/i-check and work/i-release respectively, life.jsonl for 30 real page switches and repeated tours, retainers.jsonl for a second deletion with reload. Each check waited for network idle and forced collection via CDP. Snapshot data were reduced in memory to counts, not saved with raw learner state.

| JS used bytes | Before | After |
|---|---:|---:|
| Warm two-page PDF | 4,535,708 | 4,569,108 |
| 10 switches | 4,844,188 | 4,866,664 |
| 20 switches | 4,894,948 | 4,912,976 |
| 30 switches | 4,922,128 | 4,943,116 |
| First whiteboard → guide → mock → study tour | 5,558,328 | 5,562,512 |
| Sixth tour | 6,047,524 | 6,064,660 |
| Eleventh tour | 6,228,368 | 6,275,924 |
| Sign-out | 5,916,516 | 5,964,308 |

After ten page switches +308,480 and +297,556 B both pass the 10 MiB threshold. Across 30 switches DOM nodes stayed at 509 and JS listeners at 388. Zero active tracked intervals, object URLs and portrait images at sampled boundaries. This is not a census of one-shot timers, browser internals or actual audio buffers.

**Confirmed retention.** After deletion the closed dialog kept its name and the trigger ref pointed into the removed document list. Two pre-fix snapshots showed 18 detached nodes including an article, list, text and buttons. The browser could no longer fetch the deleted page (404) and the two extracted text markers were absent, but metadata and references remained. Clearing the trigger and pending deletion on close, plus the deleted last-page pointer, reduced the detached count to zero in both post-fix withdrawal snapshots. After reload it remained zero. Escape still restores focus and deletion returns to the file input. The two post-fix checks passed, exit 0.

**Separate unresolved signal.** Tour 1 to 11 grew by 670,040 B before and 713,412 B after, with 399 listeners and 626 nodes at both endpoints in the latter run. The long tour showed 12 detached nodes at tour 11 and logout in the corrected build. A shorter reload variant showed zero after logout. The original 1.18 MB observation and these different samples do not establish a leak. Inspect retainer paths over longer sessions with actual media and account changes before clearance. Minified component names and missing synthetic markers cannot establish complete collection. No inference about image decoding, all cached citations or voice data erasure.

## Controlled logout retainer comparison

Repeated the signed 30-switch, 11-tour study, whiteboard, character switch and exam journey. Compared forced-GC CDP snapshots at tour 11, logout, a second collection and reload. Traverse from GC roots excluding weak edges. Keep only reduced paths and metrics outside Git in work/i-release.

| Input method | Tour 11 | Logout | Second GC | Reload | Logout JS bytes |
|---|---:|---:|---:|---:|---:|
| Playwright setInputFiles (paths.jsonl) |11|11|11|1|5922048|
| No upload (control.jsonl) |0|0|0|1|5740808|
| File via browser DataTransfer and change event (input.jsonl) |0|0|0|1|5865268|

The upload variants used the actual gateway and checked withdrawal, page 404 and disappearance of page content. The first retained subtree reaches a file input via HTMLInputElement and global handles. Collection alone did not remove it. Changing only how the test supplies the file eliminated this signature. The one post-reload div has a different CSS path. This implicates the input automation path in this reproduction. It cannot attribute all twelve historical nodes or establish an application leak.

Logout had zero tracked object URLs, intervals and portraits. Both upload runs had one document and 331 vs 330 JS listeners respectively. Network idle and counts do not prove every callback ended. Preview requests abort on effect cleanup. Operation teardown aborts requests and polling cleanup clears timers. Preserve the deleted-name and return-focus ref correction. Voice and portrait components remove lifecycle listeners and cancel on page exit or visibility loss. No new focus, account, speech or preview retainer established. Physical media, repeated real account changes and longer memory acceptance remain open. No teardown change.
