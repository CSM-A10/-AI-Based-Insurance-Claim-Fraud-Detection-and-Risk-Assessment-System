# Database design

PostgreSQL tables include users, roles, sessions, claims, model_metadata, predictions, risk_assessments, explanations, investigations, investigation_history and audit_logs. UUID strings are primary keys. Foreign keys preserve ownership and lineage. User email, model name and one explanation/risk per prediction are unique. Ownership, claim references and creation timestamps are indexed.

Claims contain 29-feature JSON and separate application details. Predictions store feature snapshots and exact original/calibrated probabilities, version and threshold. Audit snapshots preserve claim history without placing claim data in ordinary logs. Access to database backups and audit data must be restricted to authorized operators.

Alembic revision `001` contains explicit frozen DDL and seeds customer, investigator and admin roles. Create an empty PostgreSQL database with a dedicated owner, configure DATABASE_URL, then run `alembic upgrade head` from backend. Runtime startup never creates tables. Repeat upgrades are safe. Downgrade removes application tables and must only be used in disposable databases or under an approved recovery plan.
