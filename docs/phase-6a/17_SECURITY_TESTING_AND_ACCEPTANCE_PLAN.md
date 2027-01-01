# Security testing and acceptance plan

Local review on the merged source. No production data, live identity or model requests, external scanners, destructive tests or real alerts. No runtime changes. Previous [5I regression](../phase-5i/12_FUNCTIONAL_REGRESSION_REPORT.md) is historical and separate.

| Check | Outcome | Exit |
|---|---|---:|
| Existing focused pytest selection, synthetic SQLite and fresh loopback PostgreSQL | 87 passed, 0 failed, 0 skipped in 40.42 s. Cluster stopped |0|
| uv lock --check --offline | 77 packages resolved |0|
| uv pip check --offline | 75 installed packages compatible |0|
| Regenerated in-memory OpenAPI against checked-in JSON | Equal, 80 method operations |0|
| npm ls --offline --package-lock-only --all | ELSPROBLEMS, four missing references under optional wasm32 Tailwind oxide bundle. All four declared in bundleDependencies. Verify target packaging before concluding cause |1|
| npm ls --offline --all on current local install | ELSPROBLEMS, 34 extraneous, 14 missing and 6 invalid diagnostics. Counts are messages, not distinct vulnerabilities |1|
| npm ls --offline --package-lock-only --all --omit=dev | Runtime lock view passed |0|
| npm ls --offline --all on separate prior isolated installation after package.json and package-lock.json hash equality | Passed for that comparison tree only. Does not repair current install |0|

Reproduction from apps/api uses the project interpreter and tests/restore_drill.py cluster helper with a fresh temporary directory, random password, loopback port and ephemeral TEST_POSTGRES_DSN. Never point at an existing database. Run only the following against that disposable fixture. Discard the environment and stop the temporary cluster in finally. Controller and local logs remain outside the repo in sibling work/phase6a.

```powershell
.venv/Scripts/python.exe -m pytest -q --tb=short tests/test_auth.py tests/test_classroom_api.py tests/test_study_office.py tests/test_study_documents.py tests/test_study_retention.py tests/test_tutor_jobs.py tests/test_providers.py tests/test_mock_exams.py tests/test_preferences.py
```

Cases cover rejected tokens, key cache outage, account isolation, signed worker lifecycle, checkpoint loss, bounded Office fixtures, private intake, retention, tutor interruption and invalidation, fake-provider caps, timing-policy compatibility, concurrent submission and preferences. Database-parametrized cases exercise both engines. No doubling of the 87. No unchanged full or browser suites repeated. Documentation validation covered all 22 new files, 70 local links, both sets of 16 risk IDs, 80 operation mappings, a narrow sensitive-pattern check and tracked plus untracked whitespace. This is not a comprehensive secret scan.

Before 6J assign each [risk](16_SECURITY_RISK_REGISTER.md) an implementation owner and independent verifier. Require positive, negative, race and outage evidence for controls on the same frozen revision. Use synthetic accounts, bounded fixtures, request metadata only and fail if private markers escape into logs. Require clean isolated dependency reconciliation, approved advisory triage, deployment policy review and regression coverage across both engines and signed browser flows. Preserve failed runs separately. Live tenant, recovery, managed edge and cost work require their own approval. No externally directed testing.

## PR #53 · post-audit keyboard focus correction

[Foundation push 53117357180, job 164484560443](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/53117357180/job/164484560443) on 6f6de4fb9d8faafd4e35d06d9d3208b08c7ff23a failed after the reported 373 backend passes and 49 standalone passes. Signed integration had 36 passes and one failure. The log shows apps/web/tests/integration/study-library.spec.ts:88 observed inactive focus for the original five-second assertion following the success notice and dialog cleanup. No downloadable run artifact was listed. The precise hosted event order is unavailable.

**Reproduced locally.** In apps/web/src/components/workspace/study-library.tsx, remove closes the dialog before awaiting deletion. mutate clears activity in finally. Until React commits that change, the file input remains disabled. A next-frame callback has no ordering guarantee against that commit. In an isolated signed Chromium production build, record native focus calls, the input disabled property, active element, dialog close events and disabled-attribute mutations. Seed a synthetic text document per iteration through the real gateway. Delete 12 times at normal CPU speed and 12 at 4× slowdown, alternating direct confirmation and Escape then reopen. Observe final focus after two frames for diagnostics only.

Before correction 22/24 ended focused. Both misses were at 4×. In one, dialog close was observed at 927.1 ms and input focus attempted at 954.6 ms with disabled true. The re-enable mutation was observed at 967.0 ms. The other disabled call occurred at 1248.1 ms and the observer ran at 1319.6 ms. Focus remained on BODY in both cases. No later dialog override was observed. This confirms a matching application race without establishing the exact hosted schedule.

**Correction.** Only a successful non-aborted delete records a one-shot boolean intent. A layout effect observing activity and documents consumes it after commit when idle, before paint. It keeps no deleted row reference. The Phase 5I trigger cleanup, dialog reopen guard, name disposal, cancellation, withdrawal and preview navigation are unchanged. No test, timeout, API or dependency change.

| Local check | Result | Exit |
|---|---|---:|
| First isolated offline npm ci | ENOTCACHED for zod-validation-error, no browser results used |1|
| Isolated npm ci --strict-peer-deps --no-audit --no-fund --prefer-offline | 241 packages, Node 24.15.0 and npm 11.12.1 |0|
| npm ls --offline --all and production build | Both before and after, each passed |0|
| Candidate typecheck and lint | Both passed |0|
| Original signed study-library.spec.ts | 3 passed, 0 failed, 0 skipped, including Escape, cleanup, focus, withdrawal and cross-account checks |0|
| Separate keyboard Keep and interrupted DELETE probe | 1 passed, 0 failed, 0 skipped. Browser deliberately aborted DELETE. Error surfaced, row remained enabled and upload focus was not requested |0|
| Same paired-order diagnostic procedure | 24/24 focused after correction, zero disabled input calls. Both observation drivers returned 0 independently of focus counts |0|

The 24 observations are not 24 additional regression tests. Local logs and diagnostic scripts remain outside Git under sibling work/pr53. No change to the previous dependency evidence in the original workspace. Full suites were not repeated for this local focus-only correction. Await hosted Foundation confirmation on the corrected revision. Phase 6B remains unstarted and all release gates remain open.
