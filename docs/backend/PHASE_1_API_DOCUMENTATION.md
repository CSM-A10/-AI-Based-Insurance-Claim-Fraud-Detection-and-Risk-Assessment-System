# Frontend API contract

All routes use `/api/v1`. Obtain bearer credentials using POST auth/register then POST auth/login with email and password. Passwords require 12–128 characters. POST auth/refresh accepts refresh_token and rotates it. GET auth/me identifies the account. POST auth/logout revokes the session.

Claims POST accepts `{ "features": { ...29 required keys... }, "details": {} }`. The exact request schema is in generated OpenAPI and `synthetic_claim.json` is a synthetic example. Claim amount and policy identifiers may be recorded only in details. PATCH claims/{id} replaces features and details together. DELETE preserves history through soft deletion. GET claims supports offset, limit (1–100), q (claim ID search) and sort (newest or oldest).

POST predictions accepts `{ "claim_id": "UUID", "model_id": "overall_selected" }` or research_ann. The response contains a prediction ID, immutable feature snapshot and result with original fraud_probability, nullable calibrated_probability, probability_for_decision, risk_score, risk_category, selected_decision_threshold, model_identifier, model_id, model_version, investigation_priority, calibration_method and calibration_status. The outer model_id is a database metadata foreign key; the public selector is result.model_id. GET predictions, GET predictions/{id}, and GET claims/{id}/predictions expose permitted history. Collections return items, offset and limit.

GET predictions/{id}/explanation returns real XGBoost TreeSHAP contributions with direction and output space. ANN returns 501. Explanations can be more expensive than prediction and are cached in the database.

Investigators can POST investigations with claim_id and notes, PATCH investigations/{id} with status and notes, GET investigations, GET investigations/{id} and GET investigations/{id}/history. Status values are open, in_progress and closed. Pagination applies to collections and history.

GET analytics/overview, fraud-trends, risk-distribution, model-performance and investigation-summary require investigator permission and accept ISO date-time start/end. Values come from PostgreSQL records. Model performance explicitly reports unavailable until adjudicated labels exist. Review signals are not confirmed fraud. Historical research metrics are not substituted for live metrics.

GET models and health/models return model availability. Authenticated GET models/{id} exposes exact metadata and fitted categories. GET health verifies PostgreSQL and reports model states. Missing models return 503 for inference without substitution.

Errors use `{ "error": { "message": "..." } }`; request schema errors include fields with path/message. Status codes are 401 for missing/invalid credentials, 403 for role violations, 404 for unavailable/unauthorized resources, 409 for conflicts, 422 for invalid inputs, 429 for rate limits, 501 for unsupported explanations and 503 for model service failures. Create operations return 201. OpenAPI at /openapi.json contains typed inputs/outputs and /docs renders interactive documentation.
