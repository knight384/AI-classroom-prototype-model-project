# 02 · Executed baseline

Windows loopback, checked-out API tests/browser_server.py with disposable SQLite, one worker and synthetic provider. Existing work/phase3m-final-web Next production build served with tests/browser/provider.mjs. Checked current web src files, next.config.ts, package-lock and provider against that workspace as normalized text. No rebuild or claim of binary provenance. Main checkout lacks complete Next and Playwright executables. Browser requests restricted to this origin. Separate fixture sign-in through the real gateway flow, no production credentials. Capture process exit 0.

Each row covers 1440×900, 1280×800, 768×1024, 390×844 and 320×640 light in order, then dark at 1440 and 390. Same browser resized after navigation, so heights measure reflow, not separate cold loads. Waited for network idle on direct visits and practice heading on lesson. First five public, then signed active synthetic learner. [Manifest](SCREENSHOT_MANIFEST.md) keys use prefix-width-theme.png. Heights and small raw target counts are DOM readings. Comments combine template inspection and sampled visual review. See 11 for limits.

| Route | Prefix | Light page heights px | Under 24 in either dimension at 320 | State, friction or gap |
|---|---|---|---|---|
| `/` | root | 900, 800, 1024, 844, 640 | 0 | Public status occupies a card comparable to the sign-in task. No backend failure tested |
| `/auth/register` | register | 900, 800, 1024, 844, 640 | 2 | Test registration with password visibility. Check link spacing and validation separately |
| `/auth/forgot` | forgot | 900, 800, 1024, 844, 640 | 2 | Reset request only. No delivery or inbox verification |
| `/auth/reset` | reset | 900, 800, 1024, 844, 640 | 3 | Expired session with request link. Valid callback not exercised |
| `/auth/login` | login | 900, 800, 1024, 844, 640 | 3 | Password sign-in. Compact recovery links need touch review |
| `/account` | account | 900, 898, 1024, 844, 640 | 0 | Signed account active. Focus return after logout unverified |
| `/dashboard` | dashboard | 900, 898, 1149, 1401, 1425 | 0 | Empty recent lessons and three equal topic cards. Large hero competes with lesson choice |
| `/history` | history | 900, 898, 1024, 844, 640 | 0 | New learner history. Populated resumption and pagination untested |
| `/memory` | memory | 900, 898, 1024, 844, 656 | 0 | New learner memory. Destructive confirmation untested |
| `/study` | study | 900, 898, 1024, 844, 640 | 0 | File picker and format limits. No processing, duplicate or withdrawal in this run |
| `/notes` | notes | 900, 898, 1024, 844, 676 | 0 | Notes entry. No saved revision conflict or export in this run |
| `/tutor` | tutor | 900, 898, 1024, 844, 640 | 0 | Conversation title precedes first question. No source answer exercised |
| `/visuals` | visuals | 1787, 1787, 1787, 1924, 1967 | 0 | Reviewed diagram. Generation precedes reading. Local voice unavailable, text remains |
| `/flashcards` | flashcards | 900, 898, 1024, 919, 955 | 0 | Deck entry. No due reviews or draft decisions exercised |
| `/exams` | exams | 966, 966, 1056, 1120, 1120 | 11 | Empty goals. Priority legend without options and disabled submit |
| `/exams/mock` | mock | 967, 967, 1024, 999, 1023 | 4 | New timed examination setup. No timer expiry or scoring exercised |
| `/classroom` | classroom | 900, 898, 1024, 1343, 1366 | 0 | Topic choice. Ohm's law started after captures. Search failure untested |
| `/classroom/[id]` | lesson | 1637, 1637, 1637, 1659, 1767 | 5 | Practice ready with teacher, classmate and quiz. No submission, result or retest |

## Visual inspection

Dashboard desktop has aligned columns and consistent baselines, but a decorative ring, a large burgundy area and three identical geometric tiles give repeated emphasis. The small sidebar mixes glyphs and letters. Preserve explicit labels. At 320 the role labels remain readable and the assessment jump saves scrolling past nested classmate cards. The visual workspace stacks saving and generation ahead of the circuit. At 390 dark the goal form leaves an empty Priority topics legend. The tutor asks for a conversation title before a question. Light study limits are readable alongside the file chooser. Expired reset has an explicit way back.

No horizontal document overflow in 126 default-scale observations. This excludes enlarged text. No claim of all interaction states, exhaustive image review, physical touch, real devices or formal accessibility compliance. Missing throughout unless recorded above are loading transitions, denied access, stale and interrupted jobs, server errors, long content, populated data, recovery and alternate accounts. Historical screenshots and test source are distinct from this run.
