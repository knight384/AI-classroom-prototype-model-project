# Phase 3G core integration

A dedicated Chromium test now runs the Next.js production build and a real FastAPI and LangGraph worker against disposable, migrated SQLite storage. It generates synthetic JWT signing material for each run, uses the existing provider fixtures and keeps the business database and saver files separate. Web, API and test traffic stay on loopback. CI runs both the existing browser suite and the integrated check.

The integrated case exercises reviewed topic selection, the real gateway, lost acknowledgment after durable acceptance, backend-owned scoring, removal of session cookies and reauthentication, adaptive retest resolution, checkpoint cleanup, and retained lesson history and score. It checks that the practice projection withholds correct choices. Accessibility checks cover native modal Escape behavior, focus restoration, semantic radio controls and mobile reflow at 390 CSS pixels. Full accessibility review remains open.

## Reproduce

From apps/api, run `uv sync --locked`. From apps/web, use `npm ci --strict-peer-deps`, `npx playwright install chromium`, `npm run build` and `npx playwright test --config playwright.integration.config.ts`. On Windows PowerShell, use npm.cmd and npx.cmd where script execution policy requires it. Ports 3358 and 8358 can be changed with BROWSER_WEB_PORT and BROWSER_API_PORT. Set INTEGRATION_SCREENSHOTS to capture the real resolved observation screen.

- [Resolved memory from the real integration path](phase-3g-screenshots/resolved-memory.png)

## Verification

- Phase 3F baseline from the unchanged merge tree recorded 209 backend and 22 Chromium passing tests.
- Ruff lint and formatting, frontend lint, TypeScript and the production build passed with the new integration harness.
- Chromium integration passed in 21 seconds with the real API, SQLite and worker. Synthetic identity and model adapters were used.
- Browser regression finished with 22 passing cases. An initial run found an ambiguous alert locator that also matched the Next.js route announcer. Scoping the locator to the lesson region resolved it.

GitHub CI has been configured. Remote verification requires publication. Live Gemini, live Supabase, independent educational review, formal Phase 2 acceptance, full accessibility review, distributed checkpoint fencing, production privacy approval and student enrollment approval remain open.

## PR #16 browser CI correction

The push and pull request Foundation jobs each passed 209 backend tests. Both ran 22 Chromium cases with two workers on hosted Ubuntu and failed solely at the mobile assessment processing heading. Both runs referenced an error-context file, but their artifact listings were empty. The integrated command did not run after the failing regression command. [Push job](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47272893715/job/144839544245) · [Pull request job](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47272932639/job/144839672132)

The original test transport shared one lesson ID, receipt and pair of poll counters across browser workers. A parallel lesson creation reset that state. A controlled Windows reproduction forwarded the first submission to the real frontend gateway, observed HTTP 202, created a second lesson before forwarding the acknowledgment to the browser and observed that the first post-acknowledgment read returned queued. Playwright reproduced the missing processing heading. The reproduction establishes the shared-state race without depending on absolute timing. The original hosted jobs did not retain response traces to reconstruct their precise interleavings.

Each fixture lesson now has its own ID, receipt and status counters, and the synthetic expired refresh marker belongs to its own session token. The mobile test waits for the actual gateway acknowledgment and holds completed snapshots behind its processing assertion. It checks results separately after release. A second case exercises a completed first poll and verifies that another lesson stays ready for practice. Production polling and the Foundation workflow are unchanged.

Local verification is recorded below. WSL access was denied and the Linux Docker engine was unavailable. Hosted Linux CI is required for final confirmation.
### Windows verification

- Focused mobile assessment passed by itself and four consecutive times in the resumed serial run. A direct fixture check independently verified that a second create after HTTP 202 leaves the first lesson scoring.
- An earlier two-worker Windows attempt was interrupted after local failures that included sign-in remaining pending. These are distinct from the missing-processing reproduction. The checked-in assertions and workflow keep their existing timeouts and settings.
- The full backend run collected 209 tests and recorded 204 passes, two failures and three setup errors. Windows recorded three PostgreSQL connection timeouts, one SQLite subprocess timeout and one PostgreSQL lost lease. Both original hosted runs passed all 209 backend cases. This correction contains no Python changes.
- Locked Python sync, Ruff lint and formatting, ESLint, TypeScript, Next.js production build, generated OpenAPI and TypeScript contract comparisons, staging topology, secret-pattern and restricted-file scans, and local Markdown link checks passed.
- The resumed serial Chromium run reported all 27 cases passing, comprising four focused repeats and the full 23-case regression suite. The separate integrated Chromium scenario passed through the real API, migrated SQLite and the LangGraph worker. Windows server teardown delayed the runner summaries. Each case reported its individual result.
- The remote branch was verified at the published Phase 3H commit. GitHub CLI returned HTTP 401. The Git credential helper also failed in the Windows sandbox. Publish the local correction with a normal push to the existing branch, then check both Foundation runs.
## Post-merge verification and Windows retest

PR #16 merged at 5952fb0. The initial post-merge Foundation run passed all 209 backend tests and 22 Chromium cases. Its one browser failure was at the radio selection assertion after ArrowDown. The hosted retry then passed the backend, frontend, Chromium and integrated classroom steps. [Successful retry](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47288927267/job/144895365082). The post-merge log reported an unchecked Volt option. The assessment scheduled focus on the question legend for the next animation frame. That deferred callback could take focus from a radio after the keyboard interaction began. The correction moves the focus update into the committed layout and explicitly verifies focus before sending the key in the test. [Post-merge job](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/47288927267/job/144892311766)

All five affected Windows backend tests passed in an isolated rerun on SQLite and real PostgreSQL with the original five-second PostgreSQL connect timeout and unchanged subprocess and lease deadlines. The result was 5 passed in 122.01 seconds. The earlier trace shows three PostgreSQL connections expired during migration or test setup, the SQLite competition subprocess exceeded its 45-second deadline and a PostgreSQL reconciliation write failed its lease fence. The original server log also records checkpoints taking up to 16.6 seconds and host-side TCP connection aborts. Those observations show stalls and disconnects in the original run. They do not establish which host component caused them. The connection, subprocess and lease-fence behavior remains enforced.
