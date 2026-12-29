# Verification record

The standalone character run passed 20 tests in 1.09 s. Full pytest with SQLite and disposable loopback PostgreSQL passed 351 in 286.98 s with zero skips, errors or failures. Both exited 0. The server stopped after the run. The following subsets are included in 351. Times sum JUnit case durations including fixture work, not separate command wall times.

| Module | Passed | Seconds |
|---|---|---|
| test_characters | 20 | 0.045 |
| test_classroom_agents | 46 | 0.215 |
| test_classroom_workflow | 19 | 18.300 |
| test_tutor_jobs | 4 | 11.571 |
| test_study_documents | 2 | 9.266 |
| test_retrieval_e1 | 22 | 0.046 |
| test_retrieval_e2 | 9 | 6.734 |
| test_retrieval_e3 | 15 | 0.127 |

[Character tests](../../apps/api/tests/test_characters.py) cover closed profiles, stable digest, immutable fields, no media, pack and role rejection, unsupported-question guard text, neutral assessment display, fake provider envelopes, unchanged no-selection requests and deterministic scores across switches. The same synthetic evidence is forwarded. This tests data boundaries, not live factual adherence or account UI behavior.

| Additional check | Result | Seconds | Exit |
|---|---|---|---|
| Ruff check . | Clean | 0.105 | 0 |
| Ruff format --check . | 180 files | 0.119 | 0 |
| Five Pydantic schemas and OpenAPI | Closed objects and identical generated schema | 4.247 | 0 |
| openapi-typescript 7.13.0 | Existing local generator, identical types after newline normalization | 2.859 | 0 |
| uv lock --offline --check | 77 resolved | 0.718 | 0 |
| uv sync --offline --locked --check | 75 checked, no changes | 0.214 | 0 |
| Local review | 40 local links, table structure, sensitive patterns, Git scope and whitespace including new files, clean pinned DeepTutor | 1.522 | 0 |

Initial Ruff check exited 1. Formatting and a string wrap fixed the long lines without changing instructions. The default uv cache denied writes (exit 2). Rechecking with a disposable workspace cache succeeded. No standalone Python static checker is configured. Existing TypeScript generation was compared without running frontend typecheck, UI or integrated browser tests. Defer those to hosted CI because no frontend, API or live behavior changed. No new hosted run claimed.
