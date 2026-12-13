# Disposable restoration drill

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
