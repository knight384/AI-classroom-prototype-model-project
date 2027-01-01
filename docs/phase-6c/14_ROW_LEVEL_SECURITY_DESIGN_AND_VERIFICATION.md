# 14 Row Level Security Design And Verification

## Disposable proof, not a migration

In an isolated empty cluster create probe(owner_id uuid NOT NULL, n integer), seed one row per synthetic UUID A and B, grant schema usage and table SELECT, INSERT, UPDATE, DELETE to a non-owner NOLOGIN NOSUPERUSER NOBYPASSRLS role synthetic_reader. Enable RLS on probe. The tested predicate for all four operations is equivalent to

```sql
CREATE POLICY self_only ON probe FOR ALL TO synthetic_reader
 USING (owner_id = nullif(current_setting('classroom.subject',true),'')::uuid)
 WITH CHECK (owner_id = nullif(current_setting('classroom.subject',true),'')::uuid);
```

In each transaction SET LOCAL ROLE synthetic_reader, assert the previous setting is absent or empty, then for authenticated requests bind the verified internal learner UUID with SELECT set_config('classroom.subject', :subject, true). Never accept this value from the request body. Use SQLAlchemy pool_size 1 and max_overflow 0. Execute missing, A, missing, B, missing, A then B twelve times, rolling back the fourth through sixth transactions and committing others. One backend PID throughout 18 transactions, exit 0. No inherited visibility. Missing saw zero and could not insert. Each subject saw only its row and could insert, update and delete its temporary row. Foreign delete affected zero. Foreign insert and reassignment failed with 42501 in savepoints. Invalid UUID fails rather than selecting all. This session variable depends on trusted SQL execution and cannot secure arbitrary SQL access.

## Proposed staged change

Pilot direct owner columns on documents, conversations and decks after testing all ORM transaction entry points. Use SELECT and DELETE USING, INSERT WITH CHECK, UPDATE both. Require indexed ownership joins or composite keys for pages, messages and cards before extending. Avoid recursive account bootstrap policies, shared catalog restrictions and caller-controlled claims on global queue scans. Retain explicit predicates, restricted grants and separate checkpoint boundaries there. Claim by worker role, then rebind owner in each transaction after verifying job, account and parent. Maintenance needs separate narrowly audited policies. Migration and restore roles must reconcile row counts before reopening. Owners normally bypass unless FORCE applies. Superusers and bypass roles cannot qualify these tests.

Owner approval required before DDL. Validate non-owner clients, savepoints, external pool modes, missing bindings, lock duration and query plans in staging. Deploy bindings first. A missing binding would hide rows or block writes. Drain traffic before reverting policies and grants to reviewed snapshots, verify application predicates first, then retire bindings. No live role or application policy activated.
