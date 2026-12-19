# Future production preparation — not performed

No production provider, Supabase account, repository deployment or Git publishing was configured during Phase 3. The following is a future plan, requiring separate authorization and environment-specific verification.

## Frontend / Vercel

Use frontend/ as the project directory, the committed lockfile, Node 24 as tested, `npm ci`, `npm run build`, and the framework's Next.js runtime. A self-hosted equivalent starts with `npm start`. Configure server-only BACKEND_API_URL and exact HTTPS APP_ORIGIN. Preserve the same-origin proxy, HttpOnly/SameSite cookies, CSRF Origin checks and no-store responses. Secure cookies activate for an HTTPS APP_ORIGIN. Before a multi-instance/serverless deployment, replace process-local refresh coalescing with shared coordination or a server-side session service. The current single-process preview does not validate Vercel's multi-instance behavior.

## Backend / Render

Use Python 3.12 and backend/requirements.txt without untested ML upgrades; scikit-learn remains 1.6.1. Provision adequate CPU and RAM for both models. Retrieve trusted artifacts from controlled storage and verify every file_hashes.json digest before startup; never load arbitrary uploaded pickle/joblib files. Run `alembic upgrade head` as a controlled release step. Start `uvicorn app.main:create_app --factory --host 0.0.0.0 --port "$PORT" --workers 1 --no-access-log` from backend/. The repository's src/ validation wrapper must remain available one directory above backend/.

Set DATABASE_URL, JWT_SECRET, MODEL_ROOT and an explicit CORS policy if direct browser access is intentionally supported. Health is `/api/v1/health`; inspect its model states as well as HTTP status. Bound inference concurrency, request size and timeouts at the gateway. Shared rate limiting is needed before adding workers. Keep internal errors and claim records out of ordinary logs.

## PostgreSQL / Supabase, later

Create a managed PostgreSQL project only after authorization. Use a least-privilege application login, encrypted transport and the provider's supported connection configuration. Store the production connection string in server-side secret settings only. Use a migration-capable direct/session connection for Alembic and review transaction-pool compatibility before configuring pooled connections. Apply migrations 001 and 002 to an empty production schema; do not import synthetic preview accounts or data. Verify schema, foreign keys, indexes, transaction boundaries and idempotency with a dedicated staging database first.

## Security and operations

Require HTTPS, exact origins, secure secret storage and key rotation procedures. Configure backups, retention and tested recovery; preview volumes are not backups. Add error monitoring, capacity tests, dependency review, accessibility/operator acceptance and mobile-device testing. Establish a retention policy for audit records, claims and idempotency keys. Removing idempotency keys shortens retry guarantees and must be deliberate. Preserve human investigation notices and model provenance. Genuine/confirmed-fraud counts and live accuracy remain unavailable without adjudicated labels. ANN SHAP needs a separately approved representative background artifact.
