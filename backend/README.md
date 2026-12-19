# Claims backend

Python 3.12, FastAPI, PostgreSQL, SQLAlchemy and the existing validated ML wrapper.
Run all commands below from this backend directory. PostgreSQL must be running and its database created by an operator. Production credentials belong in environment variables or a secret manager.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
# Edit the placeholders and set the artifact directory before continuing.
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:create_app --factory --host 0.0.0.0 --port 3000
```

Both deployment packages are included at `../research/model_packages`. Set MODEL_ROOT to that absolute directory. Their file_hashes.json manifests are checked at startup. Dataset and intermediate training checkpoints are not committed. Only load trusted serialized models. The optional `scripts/import_artifacts.py` can import the manifest-listed files from the original private research ZIP into a separate directory when needed. The shared validated inference wrapper lives at `../src/phase2_input_validation.py` and must remain alongside backend/.

Registration always creates a customer. An operator can grant an existing user the investigator role through the database-backed CLI.

```bash
python -m app.admin investigator@example.test investigator
```

For tests, use a dedicated PostgreSQL database and exported settings. Never point tests at production. Tests create synthetic records and role assignments. Apply migrations first. Existing ML tests require PHASE2_PACKAGE_ROOT.

```bash
PHASE2_PACKAGE_ROOT="$MODEL_ROOT" python -m pytest tests ../tests -q
```

OpenAPI is available at `/openapi.json` and interactive documentation at `/docs`. All application routes are under `/api/v1`. No automatic claim rejection is implemented. Risk scores are signals for human investigation.

The in-process authentication limiter requires a single worker or a shared gateway limiter for multiple workers. Put HTTPS and request size limits at the deployment gateway. ANN SHAP requires a representative background artifact and currently returns 501. XGBoost TreeSHAP uses raw model log odds, not calibrated probabilities. Model loading is isolated and returns 503 when required artifacts are unavailable.
