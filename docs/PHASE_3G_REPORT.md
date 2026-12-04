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