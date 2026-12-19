# Proposed FastAPI contract

These endpoints are a Phase 3 proposal. No API was implemented in Phase 2.

- `GET /health` reports process and per-model load status.
- `GET /api/v1/models` lists model IDs, package versions, methods and availability.
- `GET /api/v1/models/{model_id}/metadata` returns the packaged schema and decision configuration.
- `POST /api/v1/predictions` accepts `{"model_id":"xgboost_standard","features":{...29 ordered metadata fields...}}` or `model_id` `ann_cost_sensitive`.

At startup, create one `FraudInference` instance from each package directory and cache them in application lifespan state. Keep failures isolated and report the unavailable model. Dispatch by explicit model ID. Do not reload per request. Require all 29 fields, validate numeric types and category membership against the stored schema, and reject extra model input fields. Return 422 for missing fields, invalid types or categories, 404 for unknown model IDs, 503 for unavailable model, and 500 with a logged internal cause for preprocessing or inference failures. Reject nonfinite and out of range probabilities. The package itself does not fully enforce these API validation rules.

Successful response should contain an application generated `prediction_id`, packaged `model_identifier`, `package_version`, `fraud_probability`, nullable `calibrated_probability`, `probability_for_decision`, `risk_score`, `risk_category`, `selected_decision_threshold`, `investigation_priority`, and `calibration_method`. XGBoost's calibration status is uncalibrated. ANN's is Platt calibrated. Package `predict` already returns the prediction fields except ID, package version and explicit calibration status. The backend should add those from application state and metadata.
