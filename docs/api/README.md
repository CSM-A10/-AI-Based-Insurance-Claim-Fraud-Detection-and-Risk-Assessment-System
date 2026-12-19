# Current API contract

Canonical schemas/routes: [schemas.py](../../backend/app/schemas.py), [main.py](../../backend/app/main.py), and generated [openapi.json](openapi.json). FastAPI prefix `/api/v1`; browser prefix `/api/backend` is a same-origin Next.js proxy. The proxy permits only supported paths and forwards query strings and Idempotency-Key. Browser requests never receive login tokens in JSON; the BFF stores access/refresh tokens in HttpOnly SameSite=Strict cookies, Secure on HTTPS.

| Capability | Methods and paths after /api/v1 | Permission |
|---|---|---|
| Register/login | POST /auth/register, /auth/login | Public, rate limited |
| Session | POST /auth/refresh, /auth/logout; GET /auth/me | Refresh token or authenticated session |
| Claims | POST/GET /claims; GET/PATCH/DELETE /claims/{id} | Owner or staff; deletion is soft |
| Predictions | POST/GET /predictions; GET /predictions/{id}; GET /claims/{id}/predictions | Claim owner or staff |
| Explanation | GET /predictions/{id}/explanation | Prediction owner or staff |
| Investigations | POST/GET /investigations; GET/PATCH /investigations/{id}; GET /investigations/{id}/history | Investigator/admin |
| Analytics | GET /analytics/{metric} | Investigator/admin |
| Models | GET /models, /health/models; GET /models/{model_id} | Availability public; metadata authenticated |
| Health | GET /health | Public; checks database and lists model states |

Credentials: email and 12–128-character password. Registration always assigns customer. Refresh tokens rotate and expire seven days after session creation. Access lifetime is fifteen minutes; logout revokes the session. No password reset/profile editing/notification endpoints exist. Never invent those controls.

## Claims and exact model inputs

POST/PATCH body: `{"features": { ...exact 29 fields... }, "details": { ...application-only data... }}`. PATCH replaces the full feature set. The exact order/types are in OpenAPI and [fitted category schema](model_input_schema.json), generated from both fitted artifacts. Age and Deductible are finite JSON numbers or null; all other inputs are supported categorical strings or null. All keys are required, extras rejected. Nulls are passed to fitted imputers. The wrapper rejects unknown categories before OHE. Model-specific categories are authoritative; do not derive options from this prose. No claim amount, PolicyNumber, target or manually supplied derived month flag enters features.

A synthetic complete request is in [synthetic_claim.json](../backend/synthetic_claim.json) (this file is a feature object; wrap it under features). Create claims before predictions. POST /predictions: `{"claim_id":"<returned claim id>","model_id":"overall_selected"}` or research_ann. No client-provided probability is accepted.

Prediction response contains id, created_at, updated_at, claim_id, database model_id, features_snapshot and result. result contains fraud_probability, calibrated_probability (null for XGBoost), probability_for_decision, risk_score, risk_category, selected_decision_threshold, model_identifier, investigation_priority, calibration_method, model_id (public identifier), model_version and calibration_status. Scores come only from the backend. Exact thresholds: .11645477 XGBoost original; .12340949170261721 ANN Platt.

XGBoost explanation: method TreeSHAP, output_space raw_margin_log_odds, base_value, top ten transformed features with signed contribution/direction, and association-not-causation notice. Truncated top ten contributions are not the entire additive sum. ANN returns 501 with an explicit missing-background limitation.

## Paging, search, errors and analytics

List envelopes are `{items, offset, limit}`; offset >=0, limit 1–100 (default20), no fabricated total. Claims support q (id substring), sort newest/oldest; claim-prediction history supports sort. Investigations support claim_id. General prediction/queue search and extra UI filters operate on the loaded page only. Do not promise server-wide filtering for unsupported parameters.

Analytics accepts ISO date-time start/end; reversed range ->422. overview returns total_claims, assessed_claims, prediction_count, review_count, model_usage, adjudication_status. risk-distribution and investigation-summary are count maps. fraud-trends returns daily_review_signals and a notice, NOT confirmed fraud. model-performance returns unavailable until adjudicated labels exist. Date ranges filter each relevant table's creation timestamps.

Errors use `{error:{message}}`; Pydantic failures also contain fields [{path,message}]. 401 unauthenticated,403 unauthorized/origin rejected,404 missing,409 conflict/idempotency mismatch,422 invalid input,429 auth rate limit,501 ANN explanation unsupported,503 unavailable model/database/upstream. A safe generic500 hides internals. Retrying creation should reuse the same Idempotency-Key; new keys intentionally create new predictions. Claim PATCH/DELETE have no idempotency key contract. The BFF never silently substitutes a model.
