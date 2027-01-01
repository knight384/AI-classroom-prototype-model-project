# Screenshot manifest

Local evidence outside version control in `work/h-timing/shots` beside the repository. Signed synthetic Chromium, production build. Set TIMING_SCREENSHOTS to an isolated directory and run the adjusted timing case in mock-exams.spec.ts to reproduce.

| File | Capture |
|---|---|
| selector.png | Desktop light, 1440 × 1024 viewport, full page, adjusted radio and 150 minutes |
| confirm.png | Dark 390 × 844 viewport, continuous clock warning and initial Go back focus |
| active.png | Dark 390 × 844 viewport, full page, server-accepted 150 minutes, guidance paused |

The separate 200% root font assertion precedes the confirmation capture. Images show standard font size.

## Historical record before the timing implementation

Local-only under ../work/h-review relative to outputs. Synthetic Playwright fixtures for DASH and ASSESSMENT, public form for login and disposable signed learners otherwise. Default means the initial browser theme (light). Sizes in CSS pixels at capture, full-page files can be taller. No screenshots staged.

| Relative file | Route | Viewport | Theme | Visible state |
|---|---|---|---|---|
| before/dialog.png | /tutor | 320×640 | light | Before, fixed actions hide help at double size |
| after/dialog.png | /tutor | 320×640 | light | After, full explanation and search label |
| login2.png | /auth/login | 631-wide | light | Browser zoom 200%, email focus |
| login4.png | /auth/login | 315-wide | light | Browser zoom 400%, email focus |
| shots/DASH_SHOTS/desktop.png | /dashboard | 1440×900 | light | Desktop activity layout |
| shots/DASH_SHOTS/width-820.png | /dashboard | 820×844 | dark | Tablet navigation |
| shots/DASH_SHOTS/drawer.png | /dashboard | 320×844 | dark | Open menu with keyboard focus |
| shots/DASH_SHOTS/failure.png | /dashboard | 1440×900 | light | History error |
| shots/DASH_SHOTS/empty-after-retry.png | /dashboard | 1440×900 | light | Recovered empty history |
| shots/ASSESSMENT_SCREENSHOTS/focus.png | /classroom/[id] | 1440×900 | light | Keyboard path |
| shots/ASSESSMENT_SCREENSHOTS/detailed-results.png | /classroom/[id] | 390×844 | light | Scored response breakdown |
| shots/TUTOR_SCREENSHOTS/guide.png | /tutor | 390×844 | default | Guide selection |
| shots/TUTOR_SCREENSHOTS/tutor-cited-answer-mobile.png | /tutor | 390×844 | default | Grounded response |
| shots/TUTOR_SCREENSHOTS/preview.png | /tutor | 390×844 | default | Citation preview |
| shots/STUDY_SCREENSHOTS/reader.png | /study | 390×844 | default | Authorized page |
| shots/VISUAL_SCREENSHOTS/board-320.png | /visuals | 320×800 | default | Narrow whiteboard controls |
| shots/FLASHCARD_SCREENSHOTS/spaced-review-mobile.png | /flashcards | 390×844 | default | Review ratings |
| shots/EXAM_SCREENSHOTS/study-plan-mobile.png | /exams | 390×844 | default | Scheduled tasks |
| shots/EXAM_SCREENSHOTS/mock-exam-mobile.png | /exams/mock | 390×844 | default | Timed question |
| shots/EXAM_SCREENSHOTS/results-tablet-dark.png | /exams/mock | 820×1100 | dark | Tablet results |

## Final 5H review · PR 50 baseline

Local evidence at sibling work/h-final. Only synthetic data. Captures and raw traces excluded from Git. Use the final native captures for enlarged guide and save controls. Zoom1/2/4 are initial diagnostics. The 200 suffix denotes root font size, not browser zoom. Engine names denote browser smoke tests. Menu images show actual scroll positions. Measurements are in matrix.jsonl under shots, contrast.jsonl, spacing.jsonl and the run logs.

| Relative image | Pixel dimensions | SHA-256 |
|---|---|---|
| chrome.png | 740 × 375 | f9adb34c714ffdd0f7173872a88c76079bc9dc699adbd6f3ac3cda3a8950406d |
| firefox.png | 740 × 375 | b15c32178b466583492e42662a10bcff7f7ae9e5f1214e7e755af0f528f8bf90 |
| msedge.png | 740 × 375 | 5395819252f43114d596536331a8b453dd0d392924c05f1736f04d94ee0aa269 |
| shots/conflict.png | 390 × 844 | b2b2b33949acf92ded363e45de35ed6d308e593531f96205940f4e1bc04612a4 |
| shots/dark-1440-lesson.png | 1440 × 900 | 23cfb315f7070193dd823ceb8bfc43b0b2210009a46cbdddccd86aaf88e3cd26 |
| shots/dark-390-lesson.png | 390 × 844 | 951527b4af7484a8a5b61089f2995a89cb14c2bcbed030c4239007048a06f053 |
| shots/dark-auth-login-200.png | 320 × 640 | 566b987304dda83d819d28114140cd99b95380b3ba789b1ffed4392de35e9731 |
| shots/dark-dashboard-200.png | 320 × 640 | b33b73c861db9535026f32fa3747814552492c97f0dfdce61c6a817508d046b3 |
| shots/dark-dialog.png | 320 × 640 | e6ed681f52cc57f3f9dfe99b3650fb5d5e6ddf34807b58c88d3f13438daf3589 |
| shots/dark-exams-200.png | 320 × 640 | 806adeeb1298fea06e5bdfc4db0fa82562bb2736f3780e523c39a83b328fe7a9 |
| shots/dark-tutor-200.png | 320 × 640 | 59147237c20e4d8f93ba4ab697a1b50baa564c04265ccaef578b0aa14ba1ebac |
| shots/dark-visuals-200.png | 320 × 640 | 58484bc1fa7b42cd6a50aa9b800d2b19e4e5d6bcf392f83ca78a5295cae3efc3 |
| shots/desktop-restored.png | 1280 × 850 | eb7b6e62deb4d4178d77841c3da461f9a76042d16b4e44f72a05edaa7be3d298 |
| shots/forced.png | 1440 × 900 | a40699fd89fda8d179fa4adf4e066dd960f4098961f6226c9b41665b1f730385 |
| shots/light-1440-lesson.png | 1440 × 900 | a75c9b6fcd3c310aac28f6139bce41e06cce32a15f924674ea53c7ff052153ab |
| shots/light-390-lesson.png | 390 × 844 | 573d72fae6fc24a445e2ccf94a2935c5b66bd1d685979ed098f67a9b1aedb68d |
| shots/light-auth-login-200.png | 320 × 640 | fcef53027c8ff20e1e71fb80c8e8a2e8b07e8c4e67d279b3961af41947b4ea2a |
| shots/light-dashboard-200.png | 320 × 640 | 595ed6ae3ab866eeafbf4c4d47a218fc7c5e116fbf4318222c7857b1aa4f1c27 |
| shots/light-dialog.png | 320 × 640 | 12a8688ad95a48f308f8000b07e461fd46e639d7767295da33c6e0546bcdd30a |
| shots/light-exams-200.png | 320 × 640 | e55d616ec1d49bef423c75b579500273ed7e5695208097181c6a2156f82dc305 |
| shots/light-tutor-200.png | 320 × 640 | 3d6ebf99af462969b0be4880a520e15299f866fa170a4775383a31da4d9d8363 |
| shots/light-visuals-200.png | 320 × 640 | 702ef63d425cd6928f81f1a08fbd75adc8e6b21254f90921b5221235a3d5d677 |
| shots/mobile-saved.png | 390 × 844 | 95da1a8dc3fc6c7cce90834fcc6664284db2e65fed1e431ce5091c57e677ca5c |
| shots/native-2apply.png | 1262 × 804 | 508eb4b5abbcc744295802ab4daf4cde7fbeab6b44d3768844517f7031f32a45 |
| shots/native-2radio.png | 1262 × 804 | d2e5251d332789dfb6717c29030556e7f84160f5e3baa783ed7873e67184c9ac |
| shots/native-2saved.png | 1262 × 804 | 705e6b1ecec8aed262815fa2b0ccef2410ea8cfedb27fe90053d967900d518ea |
| shots/native-4apply.png | 1262 × 804 | 9b0995057bf108d448e838ccba837c33008a812ac5865ca42b51807ab83f6ff0 |
| shots/native-4radio.png | 1262 × 804 | 06f1d6914301f6515dac2c20984c3b8db7df709ff3abc4ed0802169b890137c9 |
| shots/native-4saved.png | 1262 × 804 | ed44552ebd618e299a037241cacc83278b01fe324e1962ce8bcd20c24ab946b6 |
| shots/reset.png | 390 × 844 | 0a621b95eba9675674253190a7a9b371a481efd4fbdac08b350cc86733ba91ae |
| shots/zoom1.png | 1262 × 804 | 5118cb932ff005f65b5d69736f27db7b394535005f1386f62b52a18092ec899e |
| shots/zoom2.png | 631 × 402 | 1830b910aeb3972807700a7e7c6ecf1b486767b1fc80a9b57ab3f2a3a7796938 |
| shots/zoom4.png | 315 × 201 | 791a49d2f951562b45fdde0b04cbe48afa98b3ed13f8a94384577a4e7bf345bc |
| signedProbe-lesson.png | 390 × 844 | 7032e54c31fe735f686b9af76c3cfa5232a68d3c67bd09ec747d43cdcefa09ba |
| signedProbe-speech.png | 390 × 844 | 76541d4150a611094c2d786c1b123557eb9b6aca1a660a649651c647820daf5c |
| webkit.png | 740 × 375 | bc96093ec6d9ba2bfc528a2da57e1746bb78d770ecf07792686856997c68d452 |
