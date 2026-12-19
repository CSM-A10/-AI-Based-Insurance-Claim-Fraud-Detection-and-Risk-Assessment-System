# Phase 3 file manifest

Paths are relative to this project directory. This inventory compares file hashes with the working tree at the start of Phase 3, because previous phases were already uncommitted. No original research/model file was modified and no file was deleted.

## Modified (9)

- `backend/app/db.py`
- `backend/app/main.py`
- `backend/tests/test_migration.py`
- `frontend/src/app/api/backend/[...path]/route.ts`
- `frontend/src/components/ClaimForm.tsx`
- `frontend/src/components/Screens.tsx`
- `frontend/src/lib/api.ts`
- `frontend/tests/browser.spec.ts`
- `frontend/tests/readiness.test.ts`

## Created (28)

- `backend/app/idempotency.py`
- `backend/migrations/versions/002_idempotency.py`
- `backend/tests/test_phase3_integration.py`
- `backend/tests/test_phase3_transactions.py`
- `docs/phase3/ENVIRONMENT_VARIABLES.md`
- `docs/phase3/FILES_CHANGED.md`
- `docs/phase3/PHASE_3_CLOUD_PREVIEW_REPORT.md`
- `docs/phase3/PHASE_3_HANDOVER.md`
- `docs/phase3/PHASE_3_TEST_REPORT.md`
- `docs/phase3/PRODUCTION_DEPLOYMENT_GUIDE.md`
- `docs/phase3/TROUBLESHOOTING.md`
- `docs/phase3/evidence/README.md`
- `docs/phase3/evidence/artifact-integrity.json`
- `docs/phase3/evidence/assessment-result.png`
- `docs/phase3/evidence/backend-results.xml`
- `docs/phase3/evidence/browser-summary.json`
- `docs/phase3/evidence/persistence-results.json`
- `docs/phase3/evidence/phase3-desktop.png`
- `docs/phase3/evidence/phase3-investigator.png`
- `docs/phase3/evidence/phase3-mobile.png`
- `docs/phase3/evidence/preview-probes.json`
- `docs/phase3/evidence/runtime-and-schema.json`
- `frontend/tests/phase3.spec.ts`
- `frontend/tests/proxy.test.ts`
- `scripts/phase3/check_persistence.py`
- `scripts/phase3/run.py`
- `scripts/phase3/seed_review_account.py`
- `scripts/phase3/serve.py`

Private runtime configuration, credentials, process logs, test logs and PIDs remain outside the repository under /workspace/phase3-runtime. Generated build/test caches are excluded. The original research source, validation wrapper, original ML tests, initial migration and dependency manifests remain unchanged. The migration test now expects revision 002; no test was deleted.

No Git commit, push, merge or publishing operation was performed.
