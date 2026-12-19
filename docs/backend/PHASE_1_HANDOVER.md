# Phase 1 handover

The backend runs on Python 3.12 with pinned dependencies, PostgreSQL migrations, Argon2/JWT authentication, permission checks, claims and investigation history, model selection through the verified wrapper, risk results, real XGBoost SHAP and database analytics. No existing research code, wrapper or verified tests were modified. All implementation files are new under backend/ and documentation is new under docs/backend/.

Before starting the frontend phase, provision PostgreSQL, apply migrations, set a strong JWT secret and restricted CORS origins, provision the two verified artifact packages and create investigator accounts with the operator CLI. Use backend/README.md and PHASE_1_API_DOCUMENTATION.md. The frontend must preserve the exact 29-feature schema, use the model metadata categories, display original versus calibrated probabilities accurately and describe risk as decision support. Handle 501 ANN explanations and 503 unavailable models explicitly.

ANN SHAP needs an approved background dataset before support can be added. The backend intentionally reports unavailable live performance until adjudicated labels exist. Configure HTTPS, shared rate limiting for multi-worker hosting, token storage, retention and backups during deployment planning. This phase did not deploy to production or begin frontend implementation.

Created files

- `backend/.env.example`
- `backend/.gitignore`
- `backend/README.md`
- `backend/alembic.ini`
- `backend/app/admin.py`
- `backend/app/config.py`
- `backend/app/db.py`
- `backend/app/explain.py`
- `backend/app/logging_config.py`
- `backend/app/main.py`
- `backend/app/ml.py`
- `backend/app/schemas.py`
- `backend/app/security.py`
- `backend/app/services.py`
- `backend/migrations/env.py`
- `backend/migrations/versions/001_initial.py`
- `backend/requirements.txt`
- `backend/scripts/import_artifacts.py`
- `backend/tests/test_api.py`
- `backend/tests/test_migration.py`
- `backend/tests/test_security.py`
- `docs/backend/PHASE_1_API_DOCUMENTATION.md`
- `docs/backend/PHASE_1_ARCHITECTURE.md`
- `docs/backend/PHASE_1_DATABASE_DESIGN.md`
- `docs/backend/PHASE_1_HANDOVER.md`
- `docs/backend/PHASE_1_MODEL_INTEGRATION.md`
- `docs/backend/PHASE_1_SECURITY.md`
- `docs/backend/synthetic_claim.json`

- `docs/backend/PHASE_1_TEST_REPORT.md`
