# Local installation

Use Python 3.12 and Node.js 24 (the verified runtime), npm and PostgreSQL 17. Work from the repository root. The model packages are already included at `research/model_packages`; no research dataset is needed for inference. Only load trusted joblib artifacts.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
.venv/bin/pip check
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Edit these ignored files before starting. Backend: a private PostgreSQL URL using `postgresql+psycopg://`, a random JWT secret of at least 32 bytes, absolute MODEL_ROOT pointing to research/model_packages, and CORS_ORIGINS as a JSON array. Frontend: `BACKEND_API_URL=http://127.0.0.1:3000/api/v1`, `APP_ORIGIN=http://localhost:3100`. Use that exact origin in your browser; 127.0.0.1 and localhost are different origins. Environment-file syntax is dotenv; do not shell-source arbitrary secret files.

For a local database, set a strong POSTGRES_PASSWORD in your shell and use [Docker Compose](../../deployment/docker/compose.yaml), or create a dedicated database with your PostgreSQL administrator. Do not reuse production data. Set the backend URL to the matching credentials and port (Compose exposes loopback 55432).

```bash
docker compose -f deployment/docker/compose.yaml up -d
cd backend
../.venv/bin/alembic upgrade head
../.venv/bin/alembic current
../.venv/bin/uvicorn app.main:create_app --factory --host 127.0.0.1 --port 3000 --no-access-log
```

In another terminal:

```bash
cd frontend
npm ci
npm run build
npm start
```

Open http://localhost:3100. Register a synthetic customer. Customer accounts cannot access staff analytics or investigations. After registering a staff user, an authorized operator can run from backend/: `../.venv/bin/python -m app.admin investigator@example.test investigator`. This is a privileged operator action, not a self-service registration option.

Check `http://127.0.0.1:3000/api/v1/health`: database ready and BOTH models ready. Health HTTP 200 alone does not mean both models loaded; inspect the model states. OpenAPI: `/docs` and `/openapi.json`. Never bypass ValidatedFraudInference to hide errors.

If sklearn reports pickle incompatibility, use the pinned **1.6.1** environment. Missing manifests or hash mismatch produce model unavailable; restore the original package rather than editing hashes to conceal corruption. Database errors require checking credentials, migrations and networking. Origin rejection requires exact APP_ORIGIN including scheme/port. See [testing](../testing/README.md) and [deployment](../../deployment/README.md).
