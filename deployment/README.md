# Deployment options — not deployed

Production deployment has **not been executed**. The actual verified environment is temporary PostgreSQL plus local FastAPI/Next.js. No Vercel, Render or Supabase account was configured. These instructions prepare a deployment; they do not certify multi-instance production readiness.

## Sequence

1. Review the [security policy](../SECURITY.md), dataset/model rights and [acceptance report](../docs/project_handover/PHASE_4_FINAL_ACCEPTANCE_REPORT.md). Use a tested commit, not an unreviewed working tree.
2. Provision PostgreSQL with private credentials, SSL, backups and restore testing. Supabase is an option. Follow [database guidance](../database/README.md); migrations use a direct/session connection. Restrict network and database privileges.
3. Provision the backend from the repository root so both src/ and research/model_packages/ remain available. Render can build the [Dockerfile](docker/backend.Dockerfile); start with one worker and enough RAM for TensorFlow, XGBoost and SHAP. Set DATABASE_URL, JWT_SECRET, MODEL_ROOT=/app/research/model_packages, CORS_ORIGINS as a JSON array. Run `cd backend && alembic upgrade head` as an operator-controlled predeploy step, then `uvicorn app.main:create_app --factory --host 0.0.0.0 --port "$PORT" --no-access-log`. The image uses PORT default3000; the platform may set another value.
4. Verify database and both model states via /api/v1/health and /api/v1/health/models. Integrity failure must prevent that model serving. Do not edit manifests to suppress errors. Retain a pinned artifact copy; these small packages are included in Git. Future large artifacts belong in versioned object storage/release assets with matching manifests, downloaded before startup.
5. Provision Next.js on Vercel with project root frontend/, `npm ci`, `npm run build`, framework Next.js. Set server-only BACKEND_API_URL=https://<backend>/api/v1 and APP_ORIGIN=https://<frontend>. No NEXT_PUBLIC token or database secrets. Exact production origin is required; preview domains need separately configured instances.
6. Before enabling traffic, resolve cross-instance BFF refresh coordination: the existing five-second refresh deduplication map is process-local. Serverless Vercel instances do not share it. Use a shared coordination mechanism or a tested single-instance frontend deployment until this is resolved. The backend's IP rate limiter is also process-local and sees BFF IPs; configure a shared gateway limiter with trusted proxy handling before scaling. These are known deployment gates, not hidden claims of completion.
7. Enforce HTTPS, secure cookies, proxy request-body limits and timeouts that accommodate inference. Keep CORS restricted to exact authorized origins; same-origin browser BFF calls do not require wildcard CORS. Never expose database ports publicly. Disable claim-content/access-token logging. Configure application error/health/latency monitoring and alerts without payloads.
8. Register synthetic accounts and explicitly grant one staff role. Execute [production acceptance](production-checklist.md). Only then promote traffic with operator authorization.

## Rollback and operations

Pin frontend/backend commits and artifact hashes together. On release failure, route traffic back to the prior tested deployment. Ensure schema compatibility before rollback; do not automatically downgrade a live database. Restore an operator-approved backup only when necessary and with documented data-loss implications. Rotate leaked secrets and revoke sessions; changing JWT_SECRET invalidates access tokens but operators must revoke refresh sessions too. Rehearse backups/restores and plan retention/deletion policies for claims, audit and sessions.

Do not advertise a temporary owner-only Cloud preview as a public production URL. External preview verification previously encountered outbound CONNECT403; local tests do not establish Internet availability. A GitHub push is not a production deployment.
