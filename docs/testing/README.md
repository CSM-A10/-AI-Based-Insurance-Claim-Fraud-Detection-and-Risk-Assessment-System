# Phase 4 verification

The consolidated tree was tested on Python3.12 / PostgreSQL17.12 / Node24 with the existing pinned dependencies. Results are execution evidence, not training or production-performance claims.

| Check | Observed result |
|---|---|
| Backend + original ML validation suite | **50 passed, 14 subtests passed**, 1 dependency deprecation warning |
| Frontend unit tests | **15 passed**, 3 files |
| Full-stack Chromium browser suite | **17 passed**, including six viewport widths |
| ESLint / TypeScript | Passed |
| Next.js production build | Passed |
| pip check | No broken requirements |
| Fresh migrations | 001→002; disposable downgrade→base and reupgrade passed; 13 tables including alembic_version, three roles |
| Model manifests | All 13 listed files match original SHA256 |
| Original notebook source cells | Eight notebooks unchanged; outputs cleared |
| Preserved application/test code | 41 inspected files byte-identical to Phase3 source |
| Research reconciliation | Seven latest comparison rows matched saved test probabilities for six independently recomputed metrics within 1e-10 |

Backend coverage includes authentication/refresh/logout, ownership and staff roles, both actual predictions, schema/type/category/null errors, thresholds, risk, TreeSHAP, ANN501, analytics, database outage handling, idempotency concurrency and commit-before-response visibility. Browser coverage includes live form submission, immediate reads, both model selections, investigation management, analytics, cookie refresh, 375/390/768/1024/1440/1920 widths, keyboard and reduced-motion fallback. Some browser cases deliberately inject endpoint fixtures to test error/empty states; fixtures never enter the deployed runtime. See [browser output](evidence/browser-playwright.txt), [pytest output](evidence/backend-pytest.txt), [migration evidence](evidence/migrations.json), [preservation check](evidence/preservation-check.json) and [screenshots](../screenshots).

## Reproduce backend checks

Use a disposable PostgreSQL database, not production. Export DATABASE_URL, JWT_SECRET, MODEL_ROOT and PHASE2_PACKAGE_ROOT privately; MODEL_ROOT and PHASE2_PACKAGE_ROOT both point to the repository's research/model_packages. From backend/:

```bash
python -m pip check
alembic upgrade head
python -m pytest tests ../tests -q
```

## Reproduce frontend and browser checks

```bash
cd frontend
npm ci
npm run lint
npm run typecheck
npm test
npm run build
```

Start a production frontend and backend with the same disposable database. Set APP_ORIGIN to the exact browser test origin. Create a synthetic investigator from backend/ with the active test database settings:

```bash
python ../scripts/validation/create_browser_account.py /private/path/browser-account.json --disposable-test-database
```

Then from frontend/:

```bash
PHASE3_TEST_ACCOUNTS=/private/path/browser-account.json CHROME_BIN=/usr/bin/chromium FRONTEND_TEST_URL=http://localhost:3100 npm run test:e2e
```

Browser tests create their own customers and claims. Use a private account file; never commit it. Do not run browser tests on production. A real investigator account is needed for the live staff tests; do not confuse fixture-only tests with that coverage.

## Repository and research checks

```bash
python scripts/validation/repository_quality.py
python training/scripts/prepare_workspace.py /private/path/research-workspace
python scripts/packaging/build_training_archive.py /private/path/research-source.zip
```

To independently recompute metrics and regenerate the19 figures, obtain lawful access to the privately extracted original archive and install plotting dependencies. No training is run:

```bash
python scripts/validation/reconcile_research.py /private/path/Insurance_Fraud_Detection
```

The ordinary repository-quality job uses only public aggregate files. The full reconciliation requires withheld raw dataset and saved per-record probabilities, and is not forced into CI. Training itself was not rerun. The original notebook execution order is documented in training/README.md.

## Commands used in this Cloud verification

From the staging root, private runtime settings were supplied by `PHASE3_CONFIG=/workspace/phase4/test-config.json /workspace/.claims-env/bin/python scripts/phase3/run.py --test-db /workspace/.claims-env/bin/python -m pytest tests ../tests -q --junitxml=/workspace/phase4/backend-junit.xml`. That runner changes to backend/ and uses the isolated claims_phase3_tests database. Frontend commands were `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`; browser invocation was `FRONTEND_TEST_URL=http://127.0.0.1:3102 CHROME_BIN=/usr/bin/chromium npm run test:e2e`. Private configuration content is intentionally excluded. Migration tests used a newly created claims_phase4_fresh database and the standard Alembic upgrade/downgrade/upgrade commands.

An initial fresh-database setup command assumed POSTGRES_USER was exported in the existing container; it was not, so creation failed and migrations could not connect. It was corrected by using the verified postgres operating-system/database role. No application defect or data loss occurred; the subsequent fresh migration cycle passed.

## Limits

The Starlette/httpx TestClient deprecation warning remains; the verified dependency pins were preserved. GitHub-hosted CI and the new Dockerfile are configuration deliverables; local passing commands do not prove a hosted workflow/image build. No coverage percentage, full training rerun, physical-device benchmark or externally verified production deployment is claimed. The credential scan is a baseline safeguard, not a penetration test or forensic audit of old Git history.

The same backend/model, lint/type/unit/build and browser suites were rerun after moving the validated staging tree into the final Git root. Counts remained unchanged; final command logs replace staging logs in evidence/. Original pandas dataset_info.txt trailing spaces are retained deliberately for byte-level provenance and exempted through .gitattributes. Research files disable automatic line-ending conversion to preserve hashes across checkouts.
