# Phase 3 test report

**PHASE_3_BLOCKED — external preview verification pending.** All final local automated checks passed. The user authorized manual inspection of the configured HTTPS URL when the managed outbound proxy prevents external verification.

Final verification: 2026-12-19. Python 3.12, PostgreSQL 17.12, Node 24.22.3 and the existing pinned dependencies were used. scikit-learn remained 1.6.1. There were no dependency upgrades. See evidence/runtime-and-schema.json for exact runtime versions and schema counts.

## Final counts

| Suite / check | Passed | Failed | Skipped |
|---|---:|---:|---:|
| Backend, PostgreSQL, model inference and original validation tests | 50 | 0 | 0 |
| Existing unittest subtests (reported separately) | 14 | 0 | 0 |
| Frontend unit/contract/proxy tests | 15 | 0 | 0 |
| Chromium browser tests | 17 | 0 | 0 |
| ESLint | Passed | 0 | — |
| Strict TypeScript | Passed | 0 | — |
| Next.js production build | Passed | 0 | — |
| External HTTPS workflows | Not executed successfully: outbound CONNECT 403 | Blocked | Not counted as passing |

**82 passing tests plus 14 passing subtests.** Backend suite: 13.95 seconds, with one non-blocking Starlette httpx TestClient deprecation warning. Frontend unit suite: 3 files, 382 ms in the final run. Browser suite: 77.31 seconds, zero retries/flaky results, started 2026-12-19T08:00:07.667Z. Local browser tests used the final production build on 127.0.0.1:3101 with a separate local APP_ORIGIN and the same real preview backend/database. The hosted preview runs on 3100 with the exact HTTPS origin. These are distinct verification paths.

## Commands actually executed

From the project directory:

```bash
python scripts/phase3/run.py /workspace/.claims-env/bin/alembic upgrade head
python scripts/phase3/run.py --test-db /workspace/.claims-env/bin/alembic upgrade head
python scripts/phase3/run.py --test-db /workspace/.claims-env/bin/python -m pytest tests ../tests -q --junitxml=/workspace/phase3-runtime/backend-results.xml
python scripts/phase3/run.py --cwd . /workspace/.claims-env/bin/python scripts/phase3/serve.py
PHASE3_CONFIG=/workspace/phase3-runtime/local-config.json python scripts/phase3/run.py --cwd frontend ./node_modules/.bin/next start --hostname 127.0.0.1 --port 3101
python scripts/phase3/run.py /workspace/.claims-env/bin/python -c "import runpy; runpy.run_path('../scripts/phase3/check_persistence.py', run_name='__main__')"
```

From frontend/:

```bash
npm run lint
npm run typecheck
npm test
npm run build
FRONTEND_TEST_URL=http://127.0.0.1:3101 ./node_modules/.bin/playwright test --reporter=json > /workspace/phase3-runtime/browser-results.json
```

The combined backend command's output was captured in /workspace/phase3-runtime/backend-tests.txt. The original transaction regression was first run alone on the old implementation, failed with observed visibility `[0]` versus expected `[1]`, then passed after the scope fix. Existing ML tests were executed unchanged. The database is PostgreSQL, not SQLite. Fresh dedicated preview and regression databases received migrations 001/002. Alembic reapplication, schema, indexes and foreign-key enforcement were checked.

## What the checks establish

- Both real model packages initialize through ValidatedFraudInference and independently produce valid predictions. All 13 deployment artifact hashes still match their manifests. Raw field order, 29 inputs, 157 transformed columns, fitted null imputation, strict numeric/category validation, version 2.0.0, exact thresholds and calibration labels are preserved.
- The existing package's risk calculation is exercised at scores 0, 29.99, 30, 59.99, 60, 79.99, 80 and 100, using decision probabilities equal to score/100. These boundary tests deliberately inject controlled probabilities into temporary test objects; they are not represented as real model predictions or research metrics. Separate actual inference tests verify both models. Threshold tests cover threshold minus 1e-8, equality and plus 1e-8 for each package.
- Real XGBoost TreeSHAP values map to the saved transformed feature names, are ordered by absolute contribution, and sum with the base value to the model's raw margin within tolerance. ANN returns 501 and the required unsupported UI. SHAP is described as association, not causation.
- Actual claims, predictions, risk rows, investigations, history and audits are persisted with correct ownership and references. PostgreSQL constraints reject invalid relationships. Concurrent same-key submissions produce one claim; explicit prediction retries reuse the same record; conflicting payloads return 409.
- A successful API response now follows commit. Injected commit failure rolls back and returns an error; no success is sent. Missing/extra/invalid/non-finite inputs, unauthorized ownership, missing models, invalid model output, SHAP failures and database outages return safe errors.
- Authentication, HttpOnly cookies, Origin checks, session restoration, eight concurrent expired-access requests, logout revocation and role restrictions are exercised. HTTPS Secure-cookie configuration was checked by unit and internal runtime probes; external HTTPS transport was not verified. Temporary refresh outage preserves cookies. Single-process refresh coordination is verified; multi-BFF shared coordination is not implemented.
- Database-backed overview, risk distribution and investigation status counts are compared to SQL results. Total active claims, distinct assessed claims and model usage are real. Live accuracy and genuine/confirmed-fraud counts remain unavailable without adjudicated labels. Date range validation and empty future ranges are tested.
- All ten screens, actual guided claim submission, both model result paths, staff investigation updates/history, model comparison, pagination/filter controls, loading/error/empty/unavailable states, six widths (375/390/768/1024/1440/1920), keyboard navigation, reduced motion, real WebGL orbit/hotspot interaction and fallback are checked. Browser page/console errors are monitored in the screen traversal test.

## Browser test inventory

1. PASS — authentication validation, cookie security and responsive login.
2. PASS — all ten screens render against the real backend.
3. PASS — guided claim form creates a real assessment.
4. PASS — real SHAP values, ANN unsupported state and model comparison.
5. PASS — mobile navigation, fallback and actual screenshots.
6. PASS — network error is explicit.
7. PASS — interactive 3D scene and desktop evidence.
8. PASS — investigator queue and review dialog use documented contracts.
9. PASS — responsive authenticated screens at mobile and tablet widths.
10. PASS — history filters and all risk labels preserve response values.
11. PASS — proxy rejects cross-origin mutation and refreshes expired access privately.
12. PASS — loading, empty records, and unavailable model states are explicit.
13. PASS — actual model workflow preserves identities, calibration, risk and SHAP.
14. PASS — real investigator creates and updates a review with persisted history.
15. PASS — live role restrictions, analytics, invalid login and metadata.
16. PASS — parallel expired sessions refresh once and logout revokes access.
17. PASS — six widths, reduced motion, keyboard navigation and scene fallback.

The original browser suite uses isolated test-runner fixtures for certain outage/empty/risk-label/investigator UI states. New Phase 3 investigator tests use real accounts, roles, APIs and PostgreSQL history. Runtime code contains no mock fallback. Fault injection is explicitly limited to tests. Screenshots show actual synthetic records, not fabricated model outputs.

## Operational evidence and limits

A real container stop/start returned safe 503 health during the outage, then ready health after recovery. All three claims present at that checkpoint and their ownership survived. This is temporary-volume persistence, not a backup guarantee. The app's non-loopback listener and proxy health returned 200. HTTP login through the hosted instance with its configured HTTPS Origin emitted Secure/HttpOnly/SameSite=Strict cookies and no token values in JSON; the probe itself used internal HTTP and is labeled accordingly.

Earlier iterations included an expected regression failure before the transaction fix, a new test's PostgreSQL grouping-expression mistake and a TypeScript variable-shadowing error in performance collection. Each was corrected and the complete relevant suite rerun. No tests were deleted to obtain success. The final results above supersede those development runs.

The external request to the configured hostname returned managed proxy CONNECT 403. No external browser test is marked passed. Platform access/TLS transport must be checked from the owner's browser. No auto-wake launcher or uptime guarantee is available. Physical-device GPU performance, comprehensive assistive-technology auditing, production load/backup recovery and multi-instance session coordination remain outside this temporary local verification.

See [evidence](evidence/README.md), [preview status](PHASE_3_CLOUD_PREVIEW_REPORT.md) and [handover](PHASE_3_HANDOVER.md). No GitHub commit, push or merge was performed.
