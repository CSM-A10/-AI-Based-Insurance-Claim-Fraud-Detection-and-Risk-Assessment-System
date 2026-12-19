# Environment contract

| Variable | Scope | Required meaning |
|---|---|---|
| DATABASE_URL | Backend/migrations | private psycopg PostgreSQL URL; SSL for managed hosts |
| JWT_SECRET | Backend | random >=32-byte secret; keep stable across workers |
| MODEL_ROOT | Backend | absolute parent of both exact selected package folders |
| CORS_ORIGINS | Backend | JSON list of authorized browser origins, no wildcard |
| BACKEND_API_URL | Next.js server | backend URL ending /api/v1 |
| APP_ORIGIN | Next.js server | exact browser origin including scheme/port |
| PORT | Docker/backend host | HTTP listener, defaults3000 in Docker image |
| PHASE2_PACKAGE_ROOT | Model tests | same package parent as MODEL_ROOT |
| FRONTEND_TEST_URL | Browser tests | disposable frontend origin equal to APP_ORIGIN |
| PHASE3_TEST_ACCOUNTS | Browser tests | private JSON file with synthetic investigator email/password |
| CHROME_BIN | Browser tests | installed Chromium executable |

.env.example contains placeholders only. Browser code needs no production secret and no public backend URL. The older scripts/phase3 runner is an environment-specific utility, not the general production launcher.
