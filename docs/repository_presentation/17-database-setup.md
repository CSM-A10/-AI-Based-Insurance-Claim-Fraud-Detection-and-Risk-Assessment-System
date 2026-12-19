# Database setup

PostgreSQL stores users and sessions, claims, model metadata, predictions, risk assessments, explanations, investigations, investigation history, audit logs and idempotency keys. Migrations 001 and 002 create the schema and retry-safety table.

Use a dedicated local or test database, run `alembic upgrade head`, and keep credentials outside Git. The database guide covers transaction boundaries, backups, pooling and rollback considerations. Never point synthetic tests at production data.
