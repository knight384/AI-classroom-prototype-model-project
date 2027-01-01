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
