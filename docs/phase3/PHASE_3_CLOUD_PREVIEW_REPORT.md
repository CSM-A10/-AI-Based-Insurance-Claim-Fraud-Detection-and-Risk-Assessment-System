# Phase 3 cloud preview report

**Status: PHASE_3_BLOCKED — external verification remains blocked.** The complete stack runs and is internally verified. This status does not mean an external workflow passed. The user explicitly authorized providing the configured URL for manual inspection when agent-side external verification is blocked.

Configured owner preview: **(temporary owner-only preview; not a public deployment)**

This exact URL comes from the managed environment's HTTP portal configuration. It is an authenticated temporary preview for the environment owner, not public hosting. It may require the owner's platform session before showing the application's login. It has not been proven reachable from the user's browser by the agent.

| Component | Observed status |
|---|---|
| Next.js production frontend | Running on 0.0.0.0:3100; local non-loopback GET /login returned 200 |
| Same-origin backend proxy | /api/backend/health returned 200 with database and both models ready |
| FastAPI | Private 127.0.0.1:3000, one Uvicorn worker |
| PostgreSQL | 17.12, existing container claims-phase1-db; 127.0.0.1:55432 only |
| Preview database | Dedicated claims_phase3 database and claims_preview application user |
| Regression database | Separate claims_phase3_tests database |
| Migrations | 001 and 002 applied; current revision 002 |
| Standard XGBoost | Real package loaded and predicted; original probability, threshold 0.11645477 |
| Cost-Sensitive ANN | Real package loaded and predicted; Platt scaling, threshold 0.12340949170261721 |
| XGBoost SHAP | Real values; feature mapping, ordering and raw-margin additivity checked |
| ANN SHAP | Explicit unsupported 501, shown correctly by frontend |
| External HTTPS request | Blocked before application by managed outbound proxy CONNECT 403 |

## What was and was not verified

The entire local stack was tested, including real PostgreSQL writes, both models, investigator workflows and browser navigation. Browser tests use the same production build on a loopback-only test frontend at port 3101 with its own APP_ORIGIN. That test frontend shares the preview backend/database. It is not presented as an external website.

The hosted frontend uses the exact HTTPS APP_ORIGIN, Secure/HttpOnly/SameSite=Strict cookies and Origin validation. An internal HTTP probe using the configured HTTPS Origin verified the resulting cookie flags and absence of tokens in login JSON. This does not establish HTTPS cookie transport through the external gateway. No TLS checks were disabled. No hidden tunnel, proxy bypass or separate hosting account was used.

Runtime status confirmed HTTP port 3100 but no custom outbound domain grants. The user reported there is no allowed-domains control available in their editor. External curl returned CONNECT 403 before reaching the frontend. No external workflow is claimed passed. The user can now try the configured portal in their own browser and report the result. If it fails, distinguish platform authentication/access from an application error before changing code.

## Temporary database lifecycle and uptime

PostgreSQL data resides in the existing Docker volume. A controlled container stop/start preserved all three synthetic claims present at that checkpoint and their ownership; health returned 503 during the outage and recovered after restart. This proves container-restart persistence in this runtime, not backup durability or survival after environment deletion. Further synthetic records are created by subsequent tests.

The application must remain active for live inspection. Cloud sleep/restart can terminate processes. No guaranteed uptime or expiry time was supplied by the platform. There is no restart-on-wake preview launcher in this environment. The handover contains a tested manual startup command. Environment deletion/expiration can remove temporary data and private configuration; no permanent backup is promised. Available disk and platform retention limits govern capacity; no fixed database quota was supplied.

The startup script reuses the existing private container and starts the two application services. It refuses to overwrite existing listeners. Supabase remains disconnected. No Vercel, Render or Supabase account was created or modified.

## Manual inspection

Use the private `[private preview access file omitted from public distribution]` file for the synthetic investigator login, or register a customer account in the app. Do not enter real personal or insurance data. Verify login, dashboard, a new claim, both model choices, prediction history, XGBoost explanation, ANN unavailable message, investigation creation/status/history, analytics, logout and mobile navigation. The account file and configuration remain outside Git.

**NO GITHUB COMMIT OR PUSH WAS PERFORMED.** No merge, production deployment or repository publishing was performed either.
