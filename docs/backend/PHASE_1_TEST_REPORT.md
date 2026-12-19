# Phase 1 test report

Status is PHASE_1_READY for backend integration, with the documented ANN explainability limitation.

The final combined suite completed with 21 passed tests and 14 passed unittest subtests in 15.45 seconds. There were no failures or skips. One dependency warning reports that Starlette's httpx TestClient adapter is deprecated. Existing verified Phase 2 tests were run unchanged.

Executed from backend with DATABASE_URL, JWT_SECRET and MODEL_ROOT exported for the dedicated local PostgreSQL database and verified artifact directory.

```bash
/workspace/.claims-env/bin/alembic upgrade head
PHASE2_PACKAGE_ROOT=/workspace/claims-artifacts-verified /workspace/.claims-env/bin/python -m pytest tests ../tests -q
```

Database was PostgreSQL 17 in the claims-phase1-db container, bound only to loopback port 55432. Fresh databases were used while developing the initial migration. The frozen initial migration was successfully applied to claims_final, and the automated suite reapplied upgrade head and checked schema/role seeds. No production database was used.

Checks cover startup with both real packages, database connectivity and migration, registration/login, JWT refresh rotation and logout revocation, protected endpoints, customer ownership, investigator authorization, claim create/get/list, missing and extra features, invalid numeric strings/categories, nonfinite input, null handling, both inference paths and exact saved thresholds, risk and priority, real XGBoost SHAP, explicit ANN unsupported explanation, investigation history, all analytics endpoints, unavailable models and authentication rate limiting.

The SHA256-verifying artifact importer also ran successfully against the supplied ZIP. Neither trained model was changed. No training dataset was used by the API tests. All API records were synthetic.

The tests exercise local CPU inference and PostgreSQL transactions. They do not establish production capacity, backup restoration, multi-worker rate limiting or browser token storage behavior. Those deployment concerns are documented in the handover.

Live Uvicorn startup and HTTP GET /api/v1/health succeeded with database ready and both models ready. GET /openapi.json succeeded and ModelFeatures declares all 29 required fields. `pip check` reported no broken requirements.
