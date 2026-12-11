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
