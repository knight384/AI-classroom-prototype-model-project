# Regression and compatibility

[Hosted baseline](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/52706174076) matched 9382b9e. The previous 417 functional passes comprise 357 backend, 43 standalone and 17 signed. The 27 earlier targeted optimization passes overlap. This revision adds two signed scenarios, unsupported and failed intake plus multipage and account continuity. Existing scenarios also gained assertions. All changed code is local.

| Run | Result | Exit |
|---|---|---|
| Baseline signed study subset | 4 passed | 0 |
| Full backend pytest, SQLite and temporary PostgreSQL | 357 passed in 353.33 s | 0 |
| First signed study subset | 6 passed | 0 |
| Expanded signed subset with decks | 10 passed | 0 |
| Standalone Chromium | 43 passed, no failed tests in Playwright status | Numeric code not retained separately |
| First full signed Chromium | 18 passed, 1 failed | 1 |
| Isolated tutor repeat | 1 passed | Numeric code not retained separately |
| Second full signed Chromium | 19 passed in 184.537 s controller time | 0 |

Final passing inventory is 419 distinct cases. Subsets, repeated tests and benchmark probes are excluded. No skips reported. Signed tests used the production frontend, test-only authentication provider, local API, synthetic content and one worker. No browser suites ran in parallel. No functional deadlines were extended.

The first full run reached the tutor dialog but the page request failed in Chromium with net::ERR_NETWORK_IO_SUSPENDED after approximately 32 ms. The trace shows no HTTP status and the dialog displayed its unavailable message. The earlier authorization check had reached 200. The isolated rerun and unchanged full repeat passed. No evidence establishes the underlying OS cause. The isolated run also reported 2.8 hours wall time for a 9.9-second case across a host clock discontinuity. Exclude that duration from timing comparisons.

Ruff check and formatting, Python lock and environment checks, OpenAPI byte comparison, production build, ESLint, TypeScript, generated client comparison and offline npm tree check passed with exit 0. See [dependency qualifications](13_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md). No hosted run of this local revision.

## Bounded follow-up verification

The historical 419 distinct passes and 10 overlapping focused passes remain separate. On the unchanged 5E production build the signed study, notes, tutor and visual subset returned 5 passed and 1 failed, exit 1. At notes.spec.ts line 13 the foreign-Origin POST encountered ECONNRESET before the expected 403 could be verified. No evidence of an accepted cross-origin command. The unchanged isolated notes rerun passed 1/1, exit 0, including the denial, revision conflict and withdrawal. The reset cause is unresolved. These runs overlap the prior inventory and do not establish a new all-green combined run.

Both scratch route probes exited 1 after writing eight pairs each because the appended PDF step lacked its twoPages helper. Only completed route records were used. No test or production code changed in the repository. Preserve the original timeout, the suspended preview request and the targeted reset separately. No full regression or new acceptance matrix was warranted for this documentation-only disposition. The corrected standalone reader diagnostic completed eight switches, exit 0.
