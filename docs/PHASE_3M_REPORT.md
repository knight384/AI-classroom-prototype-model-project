# Phase 3M integration checkpoint

The desktop sidebar and mobile drawer group implemented destinations under Learn, Study, Exam preparation and My progress. Both examination routes are directly accessible. An exact route match takes precedence over its parent when announcing the current page. The mobile navigation regression checks keyboard activation and the single current destination.

## Security and staging

The December 11 OSV query checked 76 locked Python releases. It returned four advisories for orjson 3.13.0, the latest release available from PyPI at the time of the check. Keep production release blocked pending a compatible remediation and repeat the lockfile audit and regression. [PYSEC-2026-4403](https://osv.dev/vulnerability/PYSEC-2026-4403) · [PYSEC-2026-4404](https://osv.dev/vulnerability/PYSEC-2026-4404) · [PYSEC-2026-4405](https://osv.dev/vulnerability/PYSEC-2026-4405) · [PYSEC-2026-4406](https://osv.dev/vulnerability/PYSEC-2026-4406)

The npm lockfile audit found one low-severity minimatch advisory. Updating the transitive lock entry to 11.0.12 cleared the audit. The scan of 349 tracked paths at the Phase 3L checkpoint found zero restricted files or credential-pattern matches. Static staging topology passed. Docker runtime verification and the restore drill remain blocked by the unavailable Docker Desktop Linux engine pipe.

Keep one graph worker per database. Live Gemini and Supabase, physical voice devices, independent educational review, full accessibility review, privacy approval, distributed checkpoint fencing, formal Phase 2 acceptance and real enrollment remain open. Educational video remains deferred. Podcast deferral awaits owner approval.
