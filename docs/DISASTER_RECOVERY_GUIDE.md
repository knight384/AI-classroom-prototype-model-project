# Disposable restoration drill

## Owner decision of 16 December 2026

Both candidate rehearsals stand. Resume reliability investigation and off-host acceptance after 5I. Prior procedures are historical and confer no execution authority.

[Deferred verification register](DEFERRED_VERIFICATION_REGISTER.md) governs DV01–DV14 after Phase 5. Production and pilot remain **NO-GO**. Continue dependency checks, security regressions and serious vulnerability remediation throughout. One graph worker per database.

## Earlier record

## Candidate evidence after 6c7188f

Both [owner reports](evidence/phase4-candidates.json) confirm encrypted restore, paused and completed application rollback, and nine scoped removals each. Both overall commands exited 1 because Scout remained incomplete. Use only the [scan-only procedure](PHASE_4_CANDIDATE.md). The intermittent native failures remain unexplained. Production and pilot remain NO-GO.

## PR 30 evidence checkpoint

The [verified hardened run](PHASE_4C_REPORT.md) covers signed fixture integration on afb1fb2. Use the [candidate procedure](PHASE_4_CANDIDATE.md) for the rebuilt production images and encrypted recovery to a disposable database with cf69f8f rollback. One-off Scout metadata analysis is authorized only with existing access at no extra charge. Both candidate rehearsals passed recovery and rollback. Advisory results remain incomplete. Keep draft review open until the sanitized report and cleanup have been checked.

Production and pilot remain NO-GO. One graph worker per database. Preserve live Gemini, Supabase, physical voice, independent education, security, privacy, accessibility, capacity, off-host recovery, key management and pilot approval gates. Video remains deferred. Podcast and OCR decisions remain open. No Phase 5 implementation.

## Verified assertions

The owner completed the Linux integration pair (2/2), full suite (14/14) and [encrypted restore and rollback](PHASE_4C_REPORT.md) with exit 0. This review combines persisted flags and probe exits with actual control flow. The JSON contains no assertion-by-assertion log.

- The [controller](../infra/drill/recovery.py) waits for every one-shot process to exit. Only one graph worker runs at a time. No writers run during the single-database custom dump. This does not prove distributed fencing.
- The [crypto helper](../infra/drill/drill_crypto.py) uses a random 32-byte AES key, 12-byte nonce and authenticated project, schema and image context. An isolated child receives key and ciphertext over stdin. Alteration, truncation, wrong key and wrong context each had to produce the InvalidTag exit and no plaintext before authenticated decryption fed transactional pg_restore.
- The [application probe](../infra/drill/recovery_case.py) refuses optimized execution. It checks both epochs (1 and 0), an empty other-owner library, denial of the other owner's access to the grading job, retained page text and schema. It checks accepted state and three correct answers before resumption. Replaying deterministic answers must return the original receipt.
- The source deletion produces an owner/document receipt outside the snapshot. Reconciliation matches it and removes the withdrawn document before graph admission. Recovery checks the remaining document list and one original. Missing receipt and premature recovery were deliberately tested in [native PostgreSQL tests](../infra/drill/test_recovery.py) only. Docker supplied valid evidence. No durable deletion journal or verification of every derived copy is implied.
- Recovery forces expiry, claims a higher lease generation, requires lease_lost on stale completion, executes the resume and drains the second learner's queued job. It checks 3/3 and job success. Prior then current processes read accepted state on the source and completed results on the target. Historical compatibility is UTC-only. No schema downgrade or concurrent cutover occurred.
- In-process FastAPI live/ready/queue readings during recovery were 200/200/503 twice then 200/200/200. The first queue reading allowed either 200 or 503. After forced expiry 503 was required and after draining 200 was required. Both completed readbacks observed 200/200/200. These probes did not test external ingress.

## Operating procedure

Close admissions, drain writes and confirm the sole worker has stopped. Snapshot business database, checkpoint store, private content and deletion ledger at the same boundary. Record schema revision, build digest, counts and checksums. Encrypt copies with a separately controlled key. Preserve the later withdrawal ledger outside the restored snapshot.

Restore into new isolated targets with provider egress disabled. Validate checksums, schema compatibility and counts. Apply withdrawals and memory epochs before starting a worker. Verify a paused quiz resumes once, accepted scores survive, cross-owner reads fail and stale leases cannot publish. Compare a post-snapshot deletion with the restored source and all its derivatives. Fail closed if reconciliation is incomplete. Roll back only to a compatible build, otherwise forward-fix the isolated copy.

Record snapshot age and time to verified service. Proposed drill targets for owner review are a 24-hour recovery point and four-hour recovery time. Both measurements remain open.

## Opt-in synthetic rehearsal · Windows

Use an isolated host with a trusted PostgreSQL 18.7 bin directory containing initdb, postgres and pg_ctl. Run from apps/api after locked sync. Supply DR_PG_BIN as the absolute directory, never a data directory. No existing database URL is needed.

```powershell
$env:DR_PG_BIN = Split-Path (Get-Command pg_ctl.exe).Source
uv run --locked python -m pytest tests/restore_drill.py -qs --tb=short
```

The test initializes its own SCRAM loopback cluster with a random port and temporary credential. It stops the writer and server, copies the entire clean cluster into a new backup directory and verifies bytes. It reopens only the original to withdraw the source, then copies the backup to a separate empty target and starts that target. SQLite uses sqlite3 backup on both closed-writer stores with integrity and foreign key checks. Both use an in-memory list of subsequent withdrawals applied before job execution. Never expose a restored target before reconciliation. The fixture is synthetic and temporary. Do not use these unencrypted test copies or the in-memory ledger for production.

| Engine | Backup including checks | Restore copy including checks | Restore through validation and shutdown |
|---|---:|---:|---:|
| SQLite 3.53.1 | 0.039 s | 0.043 s | 0.876 s |
| PostgreSQL 18.7 | 5.887 s | 4.538 s | 7.055 s |

2026-12-13, Python 3.12.14, 2 passed in 49.03 s, exit 0. Initial drill passed 2 in 28.78 s. An intermediate SCRAM attempt had 1 pass and 1 failure in 14.21 s (exit 1) because initdb treated stdin marker as a filename. Temporary password file correction passed both in 49.90 s before adding Alembic checks. Timings are single samples. No pg_dump binary was present. This proves same-version cold restoration only.

Extended run after f0369d2, same command, 2 passed in 56.26 s (exit 0). Backup, restore copy, total validation respectively in seconds were 0.038, 0.041, 1.583 on SQLite and 3.882, 3.900, 7.159 on PostgreSQL. With PostgreSQL stopped a new API instance reported live 200, ready 503 and queue 503. Both restored stores had ready 200 and queue 503 after forced lease expiry, then 200 on both after recovery. Probes use separate app lifespans. In-process connection pool reconnection during failover remains unverified.

## Authenticated synthetic backup · 2026-12-14

Same opt-in pytest command above, Windows Python 3.12, cryptography 50.0.2 AESGCM. Two passed in 62.86 s, zero failures or skips, exit 0. The drill creates a new 256-bit in-memory key and random 96-bit nonce per archive. Authenticated context binds the engine and run. No key is persisted. The staged plaintext copy is temporary. Decryption authenticates before creating output, rejects links and uses the tar data filter. Both engines rejected corruption, truncation, a different key and a different context. An incomplete synthetic withdrawal list stopped reconciliation. The restored instance replayed the known withdrawal before processing jobs.

| Engine | Ciphertext bytes including nonce and tag | Snapshot through sealing | Snapshot age at restore start | Restore through verification |
|---|---:|---:|---:|---:|
| SQLite 3.53.1 | 18197 | 0.435 s | 0.578 s | 1.355 s |
| PostgreSQL 18.7 | 5656672 | 10.745 s | 12.674 s | 11.696 s |

Only small synthetic archives generated in the current test process are supported. Test databases and decrypted files are local plaintext fixtures in pytest temporary directories. Never use real data. No key escrow, off-host storage, durable withdrawal journal, restart-independent decryption or production RPO/RTO is demonstrated.

## Prior application readback

From apps/api set $env:DR_ROLLBACK='1' and run the opt-in drill with DR_PG_BIN as above. Requires Git history for 43fc16942bc45093214b39a317cc48b799974d80. A separate interpreter loads that revision's classroom tree, with the unchanged lock and migrations. The test checks the module location, prior API readiness and absence of /health/queue, owner epochs, accepted checkpoint and 3/3 score before backup, then completed result after the current code restores and drains work. No simultaneous graph workers.

First Git archive probe failed both cases in 33.69 s (exit 1) because the path was relative to apps/api. Explicit repository-root extraction passed 2 in 93.07 s, exit 0. SQLite 18163 bytes, snapshot age 0.235 s, restore and readback 8.663 s. PostgreSQL 5657159 bytes, age 11.633 s, restore and readback 20.834 s. This is compatible application readback only. Do not roll back a changed schema without a separately tested compatibility window. Isolate and forward-fix incompatible targets.

## Phase 4C synthetic Docker recovery and rollback

Run from the project root on Windows with the locked API virtual environment, both Git revisions available, and Docker Desktop running Linux containers. The build needs access to the existing base images and locked packages. No live provider keys or browser tests are required.

```powershell
.\apps\api\.venv\Scripts\python.exe .\infra\drill\recovery.py --run
```

Require exit 0 and passed true in the printed logs/drill/classdr…-recovery.json. Inspect the individual stages and cleanup entries even on failure. Share only the sanitized report. Never send database files, raw container output or environment dumps. On interruption inspect only resources carrying classroom.drill equal to the exact reported project. Do not prune the host.

### What the command checks

- Builds two non-root API images from Git archives. Candidate cf69f8f97777666c1cd0445da8741f3b8609b0f3 contains the Linux timezone correction. Prior d5a5d4bbefc3826b885fcee552b34134a2d7c0c5 is limited to UTC application readback. It lacks the required universal timezone dependency. Do not promote it for general use. Record the actual image IDs because base tags can move.
- Uses separate internal networks, randomly named volumes, fresh credentials and no host ports. Each synchronous one-shot application process exits before its replacement. The synthetic provider, worker and real FastAPI routes run inside the application image. Health requests use in-process ASGI transport, so these checks cover application readiness without external ingress or a rolling service cutover.
- Requires schema 0023_mock_exam_attempts in both images. Reads a paused lesson with accepted answers under the prior image and then the candidate. No downgrade runs. With all writers stopped, PostgreSQL 18.7 pg_dump takes one consistent custom-format snapshot of the single database holding business tables, private content and graph checkpoints. This procedure cannot coordinate separate databases, object stores, roles or grants.
- AES-256-GCM binds project, schema and image identities. Only ciphertext is staged to a temporary file. A separate interpreter receives a disposable key through standard input and releases plaintext only after authentication. Alteration, truncation, wrong key and changed context must all fail. The small dump fits in memory. No escrow or durable recovery key exists.
- Withdraws one of two private documents on the original database. A fresh PostgreSQL 18.7 target receives authenticated bytes through pg_restore in a single transaction with exit on error and no ownership or ACL restoration. Keep the same compatible server, client, extensions and schema. Never apply this command to a live database.
- Replays the exact owner and document receipt before graph admission. Requires the retained page, removal of the withdrawn resource and only one original. The simulated receipt lives in controller memory. A production system still needs an independently durable deletion journal. Failure stops admission and discards the isolated target.
- Verifies owner separation, epochs, accepted command replay, forced lease expiry, stale publication rejection, queued work and the 3/3 score. Replaces the candidate with the prior version for completed readback and returns to the candidate. Only one graph worker per database is allowed.
- Stage times include process overhead. Snapshot age starts before pg_dump. Validation time starts at decryption and ends after reconciliation and recovery. Database memory samples are point observations. Require both rollback flags, successful stages, live and ready 200, expired queue 503 followed by 200, and scoped cleanup. These measurements do not establish production RPO, RTO, capacity or release approval.
