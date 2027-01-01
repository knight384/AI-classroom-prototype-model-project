# 25 Database And Application Performance Report

Matched local SQLite comparison in milliseconds. Baseline archived from ea72582 and candidate used the same interpreter, migrations, ephemeral signer, in-process ASGI and mocked key discovery. Admit and publish 12 distinct small text documents, then 12 read iterations with all ready. Median of last ten per operation.

| Operation | Baseline | Candidate |
|---|---:|---:|
| Upload and job admission |9.004|8.559|
| Publish |7.211|6.750|
| Empty thread snapshot and one-source retrieval |2.294|2.178|
| Authenticated document list |6.031|4.478|
| Repository owner list |1.446|1.274|
| Authenticated nested page |4.622|4.864|
| Lexical retrieval |1.241|1.251|
| No-op document sweep |1.144|1.181|

Nested page increased 0.242 ms in this sample. No attribution or speedup claim. A separate compatibility run during other work recorded 12.528 ms for that page and is excluded from the matched pair. SQLite SEARCH used uq_study_document_id_owner on both keys. PostgreSQL on the empty fixture chose an index-only scan on the same key for ID projection, cost 0.14..8.16. These are not full endpoint plans.

The isolated PostgreSQL pool proof measured 0.457 ms median over the final twelve role, empty-context check, bind and read sequences excluding backend PID, mutations and commit. No deployed RLS overhead inferred. No frontend or dependency delta, zero new client source bytes. No repeated wire-transfer profile. Retain Phase 5 thresholds and open physical-device, INP, memory, loaded expiry, mixed concurrency and full performance verification.
