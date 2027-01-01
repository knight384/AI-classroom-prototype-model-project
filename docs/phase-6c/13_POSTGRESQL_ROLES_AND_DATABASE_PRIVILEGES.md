# 13 Postgresql Roles And Database Privileges

## Observed on disposable PostgreSQL 18.7

Migrating a fresh business database to head with the local drill bootstrap identity produced 31 public tables owned by classroom, no RLS, no explicit table ACLs, 38 foreign keys including 17 composite keys. The database owner has schema usage and create, PUBLIC usage. No public sequences, routines or custom default ACL records were found. Null ACL does not mean no owner access. The bootstrap login has superuser, role creation and RLS bypass. This fixture cannot qualify a runtime role.

The API, business worker and migration configuration consume DATABASE_URL. Inspect worker checkpoint configuration separately. Neither deployment credential separation nor effective inherited grants are known. Inventory pg_roles, pg_auth_members, pg_class, pg_namespace, pg_proc, pg_default_acl and pg_constraint again with authorized operator evidence before rollout, including checkpoint objects.

## Proposed separation requiring approval

* A non-login owner holds objects. An ephemeral migrator can assume it under change control. Revoke schema creation and role membership from runtime. Review future routine execution defaults and restrict search paths to trusted schemas.
* API receives schema usage, catalog select and explicit operation-specific DML on business tables from inventory 02. No DDL, arbitrary execution, checkpoints or backup access. Give sequence usage only if required.
* Worker receives claim and receipt access plus scoped reads and publication writes. Separate checkpoint credentials restricted to graph storage. Prefer bounded maintenance procedures for expiry over broad cross-owner grants.
* Restore only into quarantine with a separate operator identity. Audit membership and negative CRUD before cutover. Rotate new credentials independently. No runtime owner, superuser or BYPASSRLS. No role changes persisted.
