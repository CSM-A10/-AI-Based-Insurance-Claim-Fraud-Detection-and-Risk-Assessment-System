# Backend installation

From the repository root, create a private Python environment, install `backend/requirements.txt`, configure `DATABASE_URL`, `JWT_SECRET`, `MODEL_ROOT` and `CORS_ORIGINS`, then apply migrations from `backend/` with `alembic upgrade head`.

Start FastAPI with `uvicorn app.main:create_app --factory`. Check `/api/v1/health` and `/api/v1/health/models` before using the API. Both model packages must report ready. Full details, environment scope and safe test-database guidance are in [`docs/installation/README.md`](../installation/README.md).
