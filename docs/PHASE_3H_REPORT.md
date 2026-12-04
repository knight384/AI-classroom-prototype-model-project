# Phase 3H staging and privacy preparation

The loopback-only Compose stack separates schema migration, checkpoint initialization, API, worker and web. The API waits for Alembic. The worker waits for both initializers. The frontend waits for API readiness. The single worker policy remains mandatory. The checkpoint DSNs and migration credentials are supplied separately. The web service receives only the Supabase publishable key and URL. Compose publishes only the loopback web port. No database is provisioned by this manifest.

## Validate and operate

From the repository root, run:

```powershell
docker compose --env-file infra/staging/.env.example -f infra/staging/compose.yaml config --quiet
```

The example is for configuration validation. For a real staging exercise use an ignored env file backed by approved secret injection, direct or session-pooled PostgreSQL checkpoint connections, isolated provider/auth projects, and existing PostgreSQL infrastructure. The web bind is loopback. Terminate TLS at an authorized local proxy matching AUTH_APP_ORIGIN for authenticated checks. Test sign-ups are disabled. The worker may consume provider quota when it handles real work, so start it with approved staging configuration only. See [worker operations](WORKER_OPERATIONS_GUIDE.md), [Supabase setup](SUPABASE_AUTH_SETUP.md), and [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/).

Use the credential sets for their respective jobs. Give the runtime DB role only the business table grants required by the app, and grant the checkpoint runtime role just the saver tables. Keep backup and restore access separate from runtime grants. Run migrations and checkpoint initialization serially during deployment. Confirm a stopped worker before admitting a replacement.

## Privacy evidence and open gates

| Control | Evidence or gate |
| --- | --- |
| Scope of learning-memory clear | Phase 3G browser integration verifies checkpoint cleanup and preservation of historical scores. |
| Account erasure | Approval and implementation remain open. Erasure must inventory identity, business data, checkpoints, future uploads and exported or backed-up copies. |
| Backup and restore | Require an isolated restore drill with synthetic learners. Apply deletion records before exposing restored data. Backup retention and purge deadlines await approval. |
| Provider transfer | Review processor terms, region, payload scope and logging before any real learner data enters staging. Live provider verification remains open. |
| Incident handling | Before pilot enrollment, assign an owner and rehearse credential rotation, worker shutdown, restoration and confirmation of tenant isolation. |

## Verification

Compose v5.3.1 parsed the model using example inputs. The topology verifier passed startup order, one worker replica, loopback binding and web credential boundaries. The local Linux Docker engine was unavailable, so image builds, service startup, TLS, PostgreSQL privileges and the staging restore drill were not verified in containers. The repository's prior real-PostgreSQL test results and Phase 3G synthetic integration remain separate evidence. No public deployment, provider purchase or real enrollment was performed.

## Controlled verification and recovery

In the Python app, run the existing opt-in Gemini smoke test with approved staging credentials and synthetic content. Use the live flow in the Supabase setup guide for synthetic login. With an approved staging worker, choose a reviewed topic, submit one incorrect answer, verify the persisted observation and follow it with an eligible related lesson. Track sanitized request counts, token usage, retries, provider errors and queue age during the run. Compare them with the pre-approved provider budget and use the configured per-owner command limits. Provider token metrics cannot account for an ambiguous network failure.

For an incident, stop admissions and verify the current worker has stopped before starting a replacement. Preserve business and checkpoint storage until reconciliation. Inspect content-free job states and investigate recovery-required records using the worker guide. Restore backups into isolated stores and check migration compatibility, ownership, reconciliation and deletion records before resuming access.

## PR #16 browser CI correction

Both Foundation runs for the published staging commit failed on the shared browser fixture. The separate correction leaves staging topology and the Docker runtime blocker in place. [Correction and verification](PHASE_3G_REPORT.md#pr-16-browser-ci-correction).
