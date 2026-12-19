# System architecture

The browser uses the Next.js application and same-origin backend proxy. FastAPI authenticates requests, validates the exact claim schema, applies role permissions, persists records with SQLAlchemy and invokes a model-specific `ValidatedFraudInference` instance. PostgreSQL stores claims, predictions, risk results, investigations, history and audit records.

The two model packages are loaded once into a startup registry. Each retains its own preprocessing, feature ordering, calibration behavior and threshold. XGBoost explanations are handled by a separate TreeSHAP service; the ANN path reports its documented unsupported-explanation state.

The inspected architecture diagrams are in [`docs/architecture/README.md`](../architecture/README.md). The detailed API and database contracts remain authoritative for integration.
