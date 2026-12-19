# Phase 3 handover

**PHASE_3_BLOCKED — external HTTPS verification is pending.** Integration, local PostgreSQL persistence, both real model paths and local browser workflows are implemented and tested. The configured owner preview is running for manual inspection. Do not interpret local test success as proof of external accessibility.

Preview: (temporary owner-only preview; not a public deployment)

Read [the preview report](PHASE_3_CLOUD_PREVIEW_REPORT.md) for the exact outbound CONNECT 403 limitation, lifecycle and manual inspection instructions, and [the test report](PHASE_3_TEST_REPORT.md) for executed counts and evidence.

## Architecture and changes

The existing Next.js frontend uses its same-origin server proxy to reach private FastAPI. FastAPI uses the dedicated temporary PostgreSQL database and both existing trusted artifact packages through ValidatedFraudInference. JWT/refresh tokens stay in HttpOnly cookies at the frontend boundary. No model is served to the browser and no client database access was added.

The read-after-create defect was reproduced at the ASGI response boundary: a 201 response was emitted before another connection could see the new record. FastAPI yielded dependencies had default request scope, committing after sending the response. They now use function scope and commit before response emission. The regression fails on the old implementation and passes on the fix; commit failures roll back and return an error. Frontend visibility polling was removed.

Optional Idempotency-Key headers protect explicit retries of claim creation and prediction. PostgreSQL transaction locks coordinate concurrent requests; migration 002 stores per-user, per-operation keys and payload digests. Same-key/same-payload calls reuse the original resource; different input returns 409. The guided form supplies stable keys and does not automatically retry prediction POSTs. Independent predictions with distinct keys remain separate history records.

Database failures return safe 503 responses. Temporary refresh-service failures preserve session cookies. Concurrent refresh calls are coalesced for this single Node process; expiry of a coalesced result starts after refresh completes. Independent BFF workers still require shared coordination before production scaling. The current preview intentionally uses one Next.js process and one Uvicorn worker.

Claim predictions now support deterministic newest/oldest ordering. Investigations support server-side claim_id filtering. The frontend retrieves a latest prediction in one query and avoids scanning unrelated investigation pages. General queue/history search and risk filters remain clearly scoped to the currently loaded page. Analytics overview adds actual total active claims, distinct assessed claims and model usage. Genuine/confirmed-fraud counts and live accuracy are unavailable because adjudicated labels do not exist. XGBoost SHAP is real; ANN SHAP remains explicitly unsupported.

The original gold/white/ivory design and simplified procedural automobile, shield, scanning, motion and WebGL fallback were preserved. The vehicle is not a photorealistic licensed GLB. No dark mode or fake runtime data was introduced.

## Start / restart this temporary environment

From the project directory (the directory containing backend/ and frontend/):

```bash
python scripts/phase3/run.py --cwd . /workspace/.claims-env/bin/python scripts/phase3/serve.py
```

This reads private configuration at `/workspace/phase3-runtime/config.json`, starts only the existing claims-phase1-db container, applies migrations, and launches private FastAPI on 3000 and the preview frontend on 3100. Build frontend first if source changed: `cd frontend && npm ci && npm run build`. The runner uses the existing pinned Python environment and model directory. It prints no secrets. It refuses to stop unrelated listeners. Services need a manual restart after environment wake if they have stopped; no automatic wake launcher is installed.

Service PIDs/logs and synthetic investigator credentials are under `/workspace/phase3-runtime`, outside source control. To intentionally stop this stack, send TERM to the PID in stack.pid; the supervisor stops both child application processes. PostgreSQL is left intact. Do not stop platform services or remove the database volume.

For final browser verification, a second loopback-only frontend uses the same build with the local test origin:

```bash
PHASE3_CONFIG=/workspace/phase3-runtime/local-config.json python scripts/phase3/run.py --cwd frontend ./node_modules/.bin/next start --hostname 127.0.0.1 --port 3101
```

It is only a test listener, not the user's preview URL. Test commands and exact results are in the test report.

## Preserved work and remaining actions

Both package manifests still match all 13 deployment files. Thresholds, calibration, weights, preprocessing, research source, the verified validation wrapper and original ML tests remain unchanged. No dataset was imported for testing. scikit-learn remains 1.6.1 and dependency manifests were not upgraded.

Remaining: user verification through the configured HTTPS portal, platform resolution if external access fails, physical mobile-GPU and assistive-technology acceptance, and production-specific security/operations work described in [the future deployment guide](PRODUCTION_DEPLOYMENT_GUIDE.md). The preview is temporary and is not a production deployment. Supabase is not connected.

The correct future publishing repository is CSM-A10/-AI-Based-Insurance-Claim-Fraud-Detection-and-Risk-Assessment-System; the branch remains work. Existing changes were preserved. [FILES_CHANGED.md](FILES_CHANGED.md) identifies changes made in this phase relative to the starting working tree.

**NO GITHUB COMMIT OR PUSH WAS PERFORMED.** No Git configuration change, merge, repository synchronization or publishing was performed. All Phase 3 changes remain in this development environment. Preview approval does not authorize future GitHub publishing; that requires a separate explicit instruction.
