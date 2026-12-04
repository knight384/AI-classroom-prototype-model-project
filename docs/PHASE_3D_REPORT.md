# Phase 3D frontend foundation

The branch `feature/phase-3d-frontend-design-system` starts at `bbe85d2`, the Phase 3C merge from PR #12. The draft PR base is `main`.

## Delivery

- `/dashboard` shows recent owned lessons and reviewed topics. `/classroom` filters the catalog and starts lessons. `/classroom/{id}` follows the actual lesson lifecycle and displays the teacher explanation, classmate discussion, practice preview and aggregate completed score. `/account` retains account verification and sign-out in the shared shell.
- The workspace uses verified Supabase sessions and the Phase 3C gateway. Create and retry actions retain the same idempotency key within an unresolved page intent and use synchronous guards to prevent double clicks. Submitted assessments and full results remain Phase 3E.
- Changes are concentrated in App Router pages, shared workspace components, CSS tokens, authentication presentation, proxy matching, synthetic browser tests and these docs. API schemas and dependency lockfiles stayed unchanged. See the [design system](DESIGN_SYSTEM.md) and [future platform proposals](LEARNING_PLATFORM_VISION.md).
- Astryx CLI provided responsive scaffold guidance. Its Core template cache was unavailable. The project uses its existing Tailwind foundation without adding a second UI dependency.

## Browser screenshots

Chromium captured the running production build with the explicit synthetic Supabase and classroom transport. No shots used live configured services. The classroom screenshot deliberately includes an inert adversarial text fixture.

| Screen | Capture |
| --- | --- |
| Desktop dashboard | [Desktop dashboard](phase-3d-screenshots/dashboard-desktop.png) |
| Mobile dashboard | [Mobile dashboard](phase-3d-screenshots/dashboard-mobile.png) |
| Topic selection | [Topic selection](phase-3d-screenshots/topic-selection.png) |
| Classroom content | [Classroom content](phase-3d-screenshots/classroom-content.png) |
| Queued lesson | [Loading state](phase-3d-screenshots/lesson-loading.png) |
| Empty filter | [Empty state](phase-3d-screenshots/empty-search.png) |
| Dark mode | [Dark dashboard](phase-3d-screenshots/dashboard-dark.png) |

## Verification

| Check | Result |
| --- | --- |
| Backend | Locked uv sync and Ruff lint/format passed. Phase 3D ran 209 tests in a single pass with SQLite and PostgreSQL, with 0 failed and 0 skipped in 346.30 seconds. Phase 3C's earlier SQLite subprocess timeout remains part of its historical record. |
| Frontend | Clean strict npm install passed in a fresh Windows directory with zero advisories reported. Next.js 16.4.6, React 19.3.0, Tailwind 4.3.3 and Playwright 1.65.1 were verified. ESLint, TypeScript, production build and regenerated contract consistency passed. |
| Chromium | 13 passed, 0 failed and 0 skipped in 21.2 seconds, including the original nine cases. |
| Accessibility | Tested keyboard navigation, modal Escape and focus restoration, theme selection, reduced-motion media and 390 px reflow. Manually inspected desktop, mobile and classroom captures. Sampled primary and muted text contrast ranged from 6.47:1 to 9.41:1. Full screen-reader and WCAG conformance review remain open. |
| Publication hygiene | Secret-pattern, restricted-file, whitespace and documentation-link checks passed. |
| GitHub | The sandbox CLI returned HTTP 401 and the branch remained local. Remote CI is pending publication. |

Phase 3E can use the authenticated reading route and practice preview after separate authorization. Its scope still includes quiz inputs, submission and detailed results. Live Gemini, live Supabase, formal Phase 2 acceptance, independent educational review and enrollment approval remain open. The known in-place Windows native-module lock was not retested.