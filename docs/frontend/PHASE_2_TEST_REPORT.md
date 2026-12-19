# Phase 2 frontend test report

**PHASE_2_READY** — frontend phase acceptance passed. Production integration and deployment verification remain Phase 3; neither was performed.

Final verification date: 2026-12-18. Tests used Node.js 24.22.3, the pinned frontend dependencies, installed Chromium with software WebGL, a production Next.js build on local port 3100 and the existing FastAPI/PostgreSQL development backend on local port 3000. Both existing model packages were available. No model, threshold, calibration, backend source or prior verified ML test was changed.

## Executed checks

| Check | Command (from frontend/) | Final result |
|---|---|---|
| ESLint | `npm run lint` | Passed, no warnings or errors |
| Strict TypeScript | `npm run typecheck` | Passed |
| Unit and contract tests | `npm test` | 10 passed, 2 files, 0 failed; final repeat 1.82 seconds |
| Production build | `npm run build` | Passed; Next.js compilation, TypeScript and route generation succeeded |
| Browser acceptance | `./node_modules/.bin/playwright test --reporter=json > /workspace/frontend-final-tests.json` | 12 passed, 0 failed, 0 skipped, 0 flaky; 110.97 seconds |

Total: **22 passing automated tests** (10 unit + 12 browser). Browser execution began at 2026-12-18T16:21:52.535Z. The JSON reporter command is equivalent to the package's `npm run test:e2e` script with a different reporter. The later unit repeat ran at 16:25:13. Lint/typecheck/build were executed after the final application-code fix and before the final browser run. Subsequent changes only added documentation and copied evidence.

The production server was started with:

```bash
BACKEND_API_URL=http://127.0.0.1:3000/api/v1 APP_ORIGIN=http://127.0.0.1:3100 NEXT_TELEMETRY_DISABLED=1 npm start
```

These loopback addresses describe the tested environment, not hardcoded production configuration. The committed example uses placeholders. Browser tests create synthetic accounts and records and must run against a disposable development backend.

## Unit coverage

The ten tests cover credential validation; all 29 fields appearing once; ordered nullable inference payloads; invalid Age and Deductible values including non-finite values; unsupported categorical values; missing, extra and derived fields; retrying only read-after-create visibility checks; immediate propagation of a non-404 service failure; and a bounded number of 404 reads. Categories in the test fixture were obtained from the actual fitted preprocessing artifacts. Production forms use backend metadata, not this fixture.

## Browser coverage

1. **PASS** — authentication validation, cookie security and responsive login.
2. **PASS** — all ten screens render against the real backend.
3. **PASS** — guided claim form creates a real assessment.
4. **PASS** — real SHAP values, ANN unsupported state and model comparison.
5. **PASS** — mobile navigation, fallback and actual screenshots.
6. **PASS** — network error is explicit.
7. **PASS** — interactive 3D scene and desktop evidence.
8. **PASS** — investigator queue and review dialog use documented contracts.
9. **PASS** — responsive authenticated screens at mobile and tablet widths.
10. **PASS** — history filters and all risk labels preserve response values.
11. **PASS** — proxy rejects cross-origin mutation and refreshes expired access privately.
12. **PASS** — loading, empty records, and unavailable model states are explicit.

Live API tests exercised registration/login, protected navigation, claims, both model prediction paths, saved threshold presentation, probability/risk presentation, real XGBoost SHAP, ANN's unsupported explanation response, model metadata and comparison. All ten screen families rendered. Browser page errors and console errors were checked during screen traversal. The 3D test exercised a real canvas, orbit interaction and the hotspot. Responsive tests checked 375, 390, 768 and 1440 pixel layouts, including document overflow and mobile navigation. Cookie checks verified HttpOnly and SameSite protection; local HTTP does not use Secure cookies. A forged expired access cookie exercised private server-side refresh. A mismatched Origin mutation returned 403.

Isolated test-runner fixtures cover investigator queue actions/history, all risk labels and history filters, loading, empty records, network failure and unavailable models. They verify frontend behavior and documented request shapes; they do not prove backend investigator authorization or production analytics correctness. Runtime code contains no development data fallback. No new backend regression suite was required or claimed by this frontend-only change.

## Issues found and resolved

Earlier iterations exposed a mobile overflow issue from an absolutely positioned accessible table label and a fragile Drei HTML hotspot. The table container was bounded/positioned and the hotspot was replaced with an accessible external control plus mesh interaction. A transient immediate prediction 404 occurred once after a successful claim creation; later requests and five further immediate probes succeeded. The frontend now checks claim visibility using at most four GET attempts before sending the first prediction. It retains the saved claim and never automatically retries prediction POSTs. Three unit tests verify this guard. The precise backend cause is unproven and remains a Phase 3 investigation. The final complete browser run passed without retries or skips.

## Evidence and limits

See [screenshots and sanitized results](evidence/README.md). No test results or prediction values were fabricated. The original procedural automobile is a simplified 3D representation, not a photorealistic GLB. ANN SHAP remains unsupported by the current backend. Live model-performance metrics require adjudicated labels. Filters are explicitly scoped to loaded pages where the backend offers no matching server-side filter.

Remaining Phase 3 verification: deployed networking and exact origin configuration; HTTPS/Secure cookie behavior; refresh coordination across multiple Node workers; real operator-role workflows; assistive-technology and physical mobile-GPU testing; investigation of the observed backend read-after-create visibility issue; and deployment operations. These are documented limits, not claims of completed production integration.
