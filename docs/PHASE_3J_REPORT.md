# Phase 3J report

## Reviewed visual explanations

The authenticated Visual learning workspace serves deterministic scenes for electric circuits, Ohm's law and electric power. The scene contract bounds steps, chart points and diagram elements. Graphs require finite values and ordered horizontal coordinates. Unknown block kinds and extra executable fields are rejected. Formula text, SVG chart lines and circuit symbols come from typed data, and chart values and circuit component order have accessible text representations.

The scene API uses the existing same-origin gateway. It serves reviewed curriculum examples and the workspace displays a topic selector, step text, previous and next controls, graphs and a series circuit illustration. This checkpoint is static curriculum. Work remains on source-bound generation, saved visual resources, zoom and pan, annotations, animations, video jobs, captions and playback.

Ruff, OpenAPI regeneration and the targeted scene and study API tests passed (8 passed, one PostgreSQL-only case skipped in 12.56 seconds, exit code 0). The complete accessibility, educational and live-service acceptance gates remain open.

The signed visual API, existing study flow and contract checks passed on SQLite and real PostgreSQL (9 passed in 21.20 seconds, exit code 0). ESLint, TypeScript and the Next.js production build passed. The focused integrated Chromium test passed (1 passed in 16.3 seconds, exit code 0). It exercised signed-out rejection, step navigation, a readable chart table, topic switching, and 390-pixel reflow. [Mobile Ohm's law visual](phase-3j-screenshots/reviewed-visual-mobile.png)

The Astryx registry was unreachable. The workspace uses the existing application shell, controls, typography and theme tokens.

## Private saved visuals

Migration 0015 adds owner-scoped saved visual snapshots. The Visual learning workspace can save the current reviewed scene, reopen it after refresh and delete it. Each save is atomic and keyed by an idempotency receipt. A replay returns the same snapshot, and replay after deletion cannot recreate it. The API derives ownership from the verified learner. List, read and delete are scoped to that owner.

The isolated signed API and migration rerun passed 5 cases against SQLite and real PostgreSQL (38.76 seconds, exit code 0). A SQLite-only saved visual run passed one case and skipped the PostgreSQL case (49.86 seconds, exit code 0). The earlier combined run had 17 passes and three failures. Both study-intake cases hit their original PDF extraction deadline after passing the saved-visual assertions, and the PostgreSQL migration test hit a connection timeout. The original test deadlines were preserved. A separate SQLite study-intake rerun passed at its original limits.

Ruff, OpenAPI generation, ESLint, TypeScript and the Next.js production build passed. The signed Chromium scenario passed in 48.1 seconds with exit code 0. It saved a reviewed example, reopened it after refresh, and deleted it. [Mobile saved visual](phase-3j-screenshots/saved-visual-mobile.png)

## Source-bound generation and storyboard checkpoint

Learners can request a private visual from a completed classroom lesson or a ready study document. The API atomically accepts the command and its leased job. The worker validates the source before generation and again during fenced publication. It validates every document citation against retrieved evidence. Source deletion withdraws both pending and published visuals and invalidates stale workers. Lesson requests send the completed explanation without sending quiz or grading data.

The workspace distinguishes generated scenes from reviewed examples. Learners can reopen generated scenes, follow document citations, and navigate the whiteboard with step controls, keyboard or button panning, and bounded zoom. The signed storyboard endpoint produces deterministic shot timing, a transcript and WebVTT from the saved scene. Video encoding, durable video jobs, private playback and whiteboard annotations remain open.

The targeted SQLite and real PostgreSQL run passed 13 cases in 40.44 seconds with exit code 0. It included signed completed-lesson generation, lease replacement, source deletion, saved visuals, migrations and PDF intake at the original deadlines. The earlier Windows PDF and PostgreSQL connection timeouts did not recur in this run. Their underlying cause remains unconfirmed. The subsequent SQLite-only visual and storyboard run passed two cases and skipped two PostgreSQL-only variants in 9.40 seconds with exit code 0. Ruff and API contract regeneration passed.

The first Chromium rerun exposed an ambiguous test locator because the zoom output and step announcement both had a status role. The assertion now targets the exact step announcement. The original timeout and behavioral checks were preserved.

The complete Windows backend run passed 238 cases against SQLite and PostgreSQL in 271.29 seconds, exit code 0. The full run began before the storyboard assertions were added. Those assertions are covered by the separate targeted run above. After the test locator correction, the signed integrated Chromium case passed in 24.6 seconds, exit code 0. It exercised a private document upload, durable visual generation, a real stored page reference, inert script-like content rendering, zoom and pan, mobile reflow and source withdrawal. ESLint and the Next.js production build, including TypeScript, exited successfully. [Mobile generated visual and whiteboard](phase-3j-screenshots/generated-visual-mobile.png)

## Renderer feasibility

A local probe drew a reviewed Ohm's law chart from validated storyboard data onto fixed Chromium canvas frames, then piped those frames to the existing Playwright FFmpeg binary. FFmpeg exited 0 after encoding 48 frames at 12 fps into a 9,160-byte silent VP9 WebM at 640 × 360. The stroke was revealed by frame index. The probe uses synthetic reviewed content and lives outside the repository. It establishes an encoding path for a reviewed graph. Production renderer isolation, repeatability checks, scene coverage, storage limits and browser playback remain open.

[FFmpeg](https://ffmpeg.org/ffmpeg.html) can encode rendered frames without accepting executable scene data. [Remotion](https://www.remotion.dev/docs/renderer/render-media) would introduce a composition and renderer stack. [Manim](https://docs.manim.community/en/stable/guides/configuration.html) would require controlled, authored Python templates and its rendering dependencies. Start with a trusted fixed-frame renderer and an explicitly provisioned encoder. Treat the bundled Playwright binary as a local probe dependency.

The disposable PostgreSQL log recorded an administrator-requested connection termination during the regression exercise. The run completed successfully, and the log does not establish the cause of the earlier connection timeout.

The additional visual security tests rejected a fabricated citation before publication and rejected an executable scene block at schema validation. The targeted SQLite run passed two cases and skipped one PostgreSQL-only case in 5.58 seconds, exit code 0. The complete integrated Chromium suite passed five scenarios in 2.3 minutes. Relative links in the three updated documents, the changed-file credential-pattern scan, restricted-file check and Git whitespace checks passed.

The first standalone Chromium launch inherited `BROWSER_INTEGRATION_DIR` from the completed integration run. The browser fixture routed the topic request to the stopped integration API, which left the topic button absent. The run was stopped after two assessment timeouts. This is distinct from the earlier Windows assessment timeouts. The standalone command was rerun with the integration variable cleared and test deadlines unchanged.

A second animation encode produced the same decoded PNG at the three-second mark. This check covers the sampled frame on the local toolchain. The complete renderer and its production determinism still require verification.

The correctly isolated standalone Windows run emitted all 23 test outcomes: 20 passed and three failed. Two cases timed out waiting for Practice assessment. The completed-first-poll trace showed successful topic, lesson acceptance and lesson detail requests, and the snapshot still showed Queued. The uncertain-submission test timed out waiting for the unconfirmed-submission message. The runner stopped emitting output after its last test and was interrupted during teardown, yielding a shell exit code of 1 without a normal Playwright summary. Deadlines and assertions were preserved. The difference between the signed integration pass and the Windows standalone failures remains unexplained.

## Revised acceptance scope

The owner moved production rendering, jobs, storage and playback to [future feature expansion](FUTURE_FEATURE_EXPANSION.md). Earlier checkpoints record historical scope. Current acceptance covers the interactive whiteboard, annotations, deterministic browser animation, diagrams, accessibility and regression verification.

## Interactive whiteboard checkpoint

The whiteboard now supports step-specific plain-text annotation drafts, an opt-in graph trace, and rendered vector and geometry diagrams paired with coordinate text. Annotation drafts are in memory and clear on visual switch or page exit. The first integrated run caught the existing button display rule overriding the reduced-motion utility. Applying the utility to the trace control container resolved it. The graph also cancels an in-progress trace if reduced motion is enabled.

The rerun passed the signed visual scenario in 28.2 seconds (exit 0). It exercised literal annotation text, per-step draft restoration, clearing on visual switch, animation timing, reduced-motion visibility, mobile reflow and the existing private visual and source-withdrawal checks. [Mobile whiteboard screenshot](phase-3j-screenshots/whiteboard-annotation-mobile.png)

Ruff passed. Targeted backend visual verification passed 10 cases and skipped two PostgreSQL-only cases in 30.30 seconds (exit 0). ESLint and the Next.js production build with TypeScript passed. Changed-document relative links and Git whitespace checks passed. Astryx Core could not be downloaded from its registry. The UI uses the existing project design system.

On the revised build, the three previously failing standalone Windows assessment cases all failed again with original deadlines (exit 1). Two reached quiz submission but missed the final score assertion, and one missed the initial practice view. The first case recorded two successful lesson creations and four HTTP 200 lesson reads, with observed request times from 35 to 162 ms, and no submission request in the retained trace. The uncertain-submission case recorded the intentional test-injected HTTP 503 and no second submission request in the retained trace. The lost-acknowledgment case recorded a successful catalog read. The evidence leaves the root cause unresolved. Preserve both the Windows failures and the successful hosted PR #19 run for the earlier merge snapshot.

The complete current integrated Chromium suite passed all five scenarios in 1.5 minutes (exit 0), including a synthetic vector and geometry scene carried through the real signed gateway, durable worker and scene renderer. The visual scenario verified coordinate alternatives and desktop keyboard focus. [Desktop diagram screenshot](phase-3j-screenshots/whiteboard-diagrams-desktop.png)

GitHub job logs for the PR #19 merge independently confirmed 239 backend cases, 23 Chromium regression cases and five integrated scenarios passed. Those results cover the merge baseline. Phase 3J closeout still requires resolving or isolating the reproducible Windows assessment failures on an equivalent build and completing the outstanding regression checks.

## Revised implementation boundary at PR #20

Post-merge Foundation run 47626981273 passed at 92677f59b67ae79701c4bb85e60904918b4b98fa. The logs show 239 backend tests in 59.25 seconds, 23 standalone Chromium tests in 40.7 seconds, and five integrated scenarios in 34.7 seconds. Frontend and contract checks passed. The signed diagram scenario verifies coordinate alternatives, desktop focus and mobile reflow. Full accessibility and educational reviews remain open.

The bounded Windows trace comparison used the existing focused runner evidence. Successful lesson reads in the completed-first-poll trace arrived about two seconds apart, consistent with the client's default pending poll delay and the fixture's queued-to-awaiting-answers read transition. The later submission was missing from that trace; the uncertain case captured the fixture-injected 503 but lacked its expected retry. The lost-acknowledgment case recorded catalog success but lacked the later creation request. These observations locate different missing transitions and leave their cause unresolved. No test assertion or deadline changed.

Revised Phase 3J implementation is complete. Hosted automated verification passed on the merge. Windows standalone verification remains open, alongside the existing release gates.
