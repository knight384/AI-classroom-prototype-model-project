# Phase 3M integration checkpoint

The desktop sidebar and mobile drawer group implemented destinations under Learn, Study, Exam preparation and My progress. Both examination routes are directly accessible. An exact route match takes precedence over its parent when announcing the current page. The mobile navigation regression checks keyboard activation and the single current destination.

## Security and staging

The December 11 OSV query checked 76 locked Python releases. It returned four advisories for orjson 3.13.0, the latest release available from PyPI at the time of the check. Keep production release blocked pending a compatible remediation and repeat the lockfile audit and regression. [PYSEC-2026-4403](https://osv.dev/vulnerability/PYSEC-2026-4403) · [PYSEC-2026-4404](https://osv.dev/vulnerability/PYSEC-2026-4404) · [PYSEC-2026-4405](https://osv.dev/vulnerability/PYSEC-2026-4405) · [PYSEC-2026-4406](https://osv.dev/vulnerability/PYSEC-2026-4406)

The npm lockfile audit found one low-severity minimatch advisory. Updating the transitive lock entry to 11.0.12 cleared the audit. The scan of 349 tracked paths at the Phase 3L checkpoint found zero restricted files or credential-pattern matches. Static staging topology passed. Docker runtime verification and the restore drill remain blocked by the unavailable Docker Desktop Linux engine pipe.

Keep one graph worker per database. Live Gemini and Supabase, physical voice devices, independent educational review, full accessibility review, privacy approval, distributed checkpoint fencing, formal Phase 2 acceptance and real enrollment remain open. Educational video remains deferred. Podcast deferral awaits owner approval.

The Windows production build emitted 22 static chunk files totaling 813569 bytes before compression. This measures build output across routes. Browser cache, request timing and live-provider latency require separate measurements.

The production build (including TypeScript) and ESLint passed. The first standalone Chromium run passed 23 of 24 (2.6 minutes, exit 1). The lesson startup assertion timed out before the practice assessment became visible. After adding explicit checks for the creation acknowledgment and route transition, that case passed. The second run passed 23 of 24 (4.7 minutes, exit 1). A different case timed out at sign-in before reaching its lost-acknowledgment behavior. The new keyboard navigation case passed in both runs.

The integrated run passed 11 of 13 (7.6 minutes, exit 1). The classroom worker scenario exceeded the 90-second test limit and the generated flashcard review scenario also failed. This run overlapped the second standalone run. The overlap limits timing comparisons. The cause remains unconfirmed. Next inspect the two integration traces against API and worker timings, then rerun the affected cases sequentially on isolated services before repeating full regression. The Phase 3L results above apply to their earlier checkpoint.

## PR #24 verification

Both pre-merge Foundation workflows passed. The reported post-merge Foundation result on 9c4178ad44e07410ad9b2d0e31ba40ed5cbf3d47 was 259 backend cases in 81.81 seconds, 24 standalone Chromium cases in 42 seconds and 13 integrated cases in 1.3 minutes. Local main and the development branch matched origin/main before this documentation change. [Foundation run 48778853895](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/48778853895)

The isolated Windows standalone run exercised all 24 cases and the signed integration run passed all 13 existing scenarios in 2.1 minutes, exit 0. The earlier classroom trace contained 77 timed classroom gateway requests across browser contexts, median 886 ms, maximum 4,037 ms. The earlier draft trace contained 80, median 1,231 ms, maximum 3,110 ms. The draft assertion saw zero prompts within five seconds after generation. Several HTTP reads succeeded. Browser elapsed times include gateway, service and host scheduling and cannot attribute the earlier failures to a particular layer. Assertions and deadlines were preserved.

Desktop and mobile keyboard, focus restoration, reduced motion and accessible UI projections have automated coverage. Foreground/background, muted/card and primary-button text/fill contrast ratios computed from CSS tokens were 15.16, 6.66 and 6.47 in light mode, and 15.69, 8.48 and 8.26 in dark mode. Full rendered-state contrast and physical screen-reader testing remain open. [Mobile navigation capture](phase-3m-screenshots/mobile-navigation.png)

The repeated npm audit returned zero findings (exit 0). The Python audit matched four OSV records across 76 locked public packages. A tracked-file scan covered 359 paths with zero restricted files and zero credential-pattern matches (exit 0). Locked Python sync, Ruff check, Ruff formatting across 153 files, production frontend build, ESLint, explicit TypeScript and API contract comparison passed. Staging topology passed. The Docker Linux engine pipe was still unavailable.

## Final local regression at the PR #24 baseline

Standalone Chromium passed 24/24 with disposable local authentication. The original integrated suite passed 13/13 (2.1 minutes, exit 0). The expanded suite passed 14/14 (4.3 minutes, exit 0). Its added scenario completed an owned classroom assessment, generated a private note from the completed lesson, generated a whiteboard and checked its link against the exact lesson URL. The simulated provider exercised both publication paths. All browser suites reported zero skips.

Complete backend regression on SQLite and real PostgreSQL 18.7 passed 257 and failed two (2,648.15 seconds, exit 1, zero skips). Both failures involved SQLite test subprocess deadlines. The checkpoint start process timed out and binary document extraction raised extraction_timeout. Both original cases passed together in isolation (129.75 seconds, exit 0, zero skips). The expanded browser run overlapped part of the backend run. The cause of the Windows timing variability remains open. Hosted results apply to the merged baseline. Release remains blocked. The documentation link check resolved 232 local targets in 56 documents (exit 0).
