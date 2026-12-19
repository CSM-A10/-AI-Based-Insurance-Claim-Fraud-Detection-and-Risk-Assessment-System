# PostgreSQL data model and operations

Canonical schema: [SQLAlchemy models](../backend/app/db.py). Canonical migrations: [backend/migrations](../backend/migrations). They are not duplicated here. Revision 001 creates the domain tables and customer/investigator/admin roles; 002 adds persistent idempotency keys. PostgreSQL was verified locally on 17.12. Supabase has not been connected.

| Table | Purpose / key constraints |
|---|---|
| roles | name primary key |
| users | UUID string PK, unique email, Argon2 hash, role FK |
| sessions | user FK, hashed refresh token, revocation, creation time |
| claims | user FK, exact model features JSON, separate application details JSON, soft deletion |
| model_metadata | unique model name, package metadata JSON |
| predictions | claim/model FKs, immutable feature snapshot and full result JSON |
| risk_assessments | unique prediction FK and persisted risk output |
| explanations | unique prediction FK, real explanation output JSON |
| investigations | claim/investigator FKs, status and notes |
| investigation_history | investigation/actor FKs, each status/note transition |
| audit_logs | actor FK, action/resource id, controlled snapshot |
| idempotency_keys | composite user/operation/key PK, request digest and resulting resource id |

Domain rows have application-generated UUID identifiers, timezone-aware created_at/updated_at timestamps. Indexed claim/user/investigation FKs and creation timestamps support current queries. JSON is SQLAlchemy JSON (not a claim that JSONB indexes exist). Multiple predictions are preserved; soft deletion does not erase audit or prediction history. Prediction.model_id is a database model-row id; result.model_id is the public model choice.

Transactions commit BEFORE success is sent (function-scoped dependencies). Failure rolls back. Idempotency is explicit for claim/prediction POSTs; identical keys with different payloads return 409. PostgreSQL serialization prevents concurrent duplicate creation. This is not a general event-sourcing system.

## Setup, migrations, backup

Create a dedicated database and role with the required schema privileges. Set DATABASE_URL privately, then from backend/: `alembic upgrade head` and `alembic current`. Use a direct connection or session pool for migrations. Never run tests against production. Tests require a separate database; do not grant the application role cluster superuser privileges.

Before an upgrade, take an encrypted database backup and verify restore into a separate database. Use provider snapshots/PITR where supported and rehearse `pg_dump`/`pg_restore` with private credentials. No dumps belong in this repository. Prefer rollback to a compatible application image; migration downgrades can destroy data and require an operator-reviewed backup/restore plan. The current 002 downgrade removes idempotency records.

SQLAlchemy currently uses its default bounded QueuePool and pool_pre_ping. Size worker count and provider session-pool limits together. For Supabase use the operator-provided SSL connection string, verify TLS certificates, and prefer session pooling for this synchronous psycopg application. Transaction-pool compatibility and prepared statements must be tested before selecting that mode. No production pooling/load test is claimed.
