# Phase 3 environment variables

The private preview configuration is `/workspace/phase3-runtime/config.json`, outside the repository, mode 0600. Never copy it into Git. `scripts/phase3/run.py` reads it without printing values. A separate local verification configuration changes only APP_ORIGIN to the loopback test frontend on port 3101. Both use the same synthetic preview database; backend regression tests use a separate database.

| Variable | Consumer | Purpose |
|---|---|---|
| DATABASE_URL | FastAPI, Alembic | Dedicated PostgreSQL application user; preview database `claims_phase3`; regression database `claims_phase3_tests` |
| JWT_SECRET | FastAPI only | Random private signing secret, at least 32 characters |
| MODEL_ROOT | FastAPI only | `/workspace/claims-artifacts-verified`, containing the two verified packages |
| BACKEND_API_URL | Next.js server only | Private backend URL ending in `/api/v1` |
| APP_ORIGIN | Next.js server only | Exact external HTTPS preview origin, without trailing slash |
| CORS_ORIGINS | FastAPI | Default empty list: browser traffic uses the same-origin Next.js proxy |
| PHASE3_CONFIG | Command runner | Optional path to private JSON configuration |
| PHASE2_PACKAGE_ROOT | Existing ML tests | Set to MODEL_ROOT by the runner |
| FRONTEND_TEST_URL | Playwright | Browser test origin; local verification uses port 3101 |
| PHASE3_TEST_ACCOUNTS | Playwright | Private synthetic investigator account file |
| TF_NUM_INTRAOP_THREADS, TF_NUM_INTEROP_THREADS, OMP_NUM_THREADS | ML runtime | CPU thread bounds for this preview |

No database password, JWT signing secret or refresh token is placed in a NEXT_PUBLIC variable. The frontend browser calls `/api/backend/*` only. Existing `.env.example` files remain placeholder-only. Do not reuse temporary preview credentials in production.

The preview runs one Next.js server and one Uvicorn worker. Its refresh coalescing and authentication rate limiter are process-local. Production horizontal scaling requires a shared session/refresh coordinator and a shared rate limiter; do not launch multiple independent BFF workers under the current configuration.
