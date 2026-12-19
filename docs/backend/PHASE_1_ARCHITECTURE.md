# Phase 1 architecture

A modular FastAPI monolith lives in `backend/`. `app/config.py` reads environment settings, `db.py` owns SQLAlchemy entities, `schemas.py` defines strict requests and typed responses, `security.py` implements tokens and passwords, `services.py` owns claim and investigation operations, `ml.py` manages models, and `explain.py` computes SHAP. `main.py` composes routes and dependencies.

Application lifespan loads each verified wrapper once, records model metadata and verifies database connectivity. Each model has a lock. Synchronous route functions run in FastAPI's worker pool so inference does not execute on the event loop. PostgreSQL transactions wrap requests. Predictions are appended with immutable feature snapshots and model configuration, while claim edits retain previous inputs in restricted audit records. Deletion is soft.

No frontend, training or production deployment was performed. The single-process rate limiter is intended for the initial single-worker deployment. Multiple workers require a shared gateway limiter. Models are held per process, so size worker counts against available memory.
