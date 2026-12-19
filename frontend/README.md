# Aurelia frontend

A light-mode automotive insurance workspace built with Next.js App Router and the existing FastAPI contracts. Run commands from `frontend/`. Node.js 22 or newer is recommended. This implementation was tested with Node.js 24.22.3.

```bash
npm ci
cp .env.example .env.local
# Replace the two placeholder addresses before starting.
npm run dev
```

`BACKEND_API_URL` is the server-only FastAPI base address ending in `/api/v1`. `APP_ORIGIN` is the exact browser origin, including its scheme and development port. The browser calls the same-origin `/api/backend` proxy. No backend address, signing key or refresh token is exposed through a `NEXT_PUBLIC_*` variable. HTTPS origins produce Secure HttpOnly cookies. HTTP cookie transport is limited to local development.

```bash
npm run lint
npm run typecheck
npm test
npm run build
npm start
```

The application defaults to port 3100. The FastAPI backend and its PostgreSQL database must be running with both artifact packages configured. No frontend fixtures are enabled at runtime. Unavailable APIs produce explicit error states.

Browser verification requires a running production frontend and a disposable development backend. It creates synthetic accounts, claims and actual predictions. It must never run against production. Targeted browser tests use isolated endpoint fixtures for investigator UI, risk-label/filter coverage, outages, loading, empty records and unavailable models. Fixtures exist only in the test runner.

```bash
# Use a supported installed Chromium, or install Playwright's browser and set CHROME_BIN.
CHROME_BIN=/usr/bin/chromium FRONTEND_TEST_URL=http://127.0.0.1:3100 npm run test:e2e
```

For local live tests, APP_ORIGIN must equal FRONTEND_TEST_URL. The browser test configuration uses software WebGL when necessary. Development renders can differ from production due to React diagnostics, so final evidence is captured against `npm start` after a build.

See `../docs/project_handover/PHASE_4_FINAL_ACCEPTANCE_REPORT.md` and `../docs/testing/README.md` for current verification. Earlier Phase 1–3 reports are historical evidence. No production deployment has been performed.
