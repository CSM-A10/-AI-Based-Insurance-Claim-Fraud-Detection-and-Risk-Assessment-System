# Standard XGBoost deployment

The overall selected package is `Overall_Selected_Model`, version 2.0.0. It includes `xgboost_standard.joblib`, its fitted preprocessor, inference module, package metadata, requirements and hash manifest.

The package uses the original probability method and exact decision threshold `0.11645477`. Startup verifies manifest hashes and the backend returns a model identifier, version, threshold, risk result and `uncalibrated` calibration status. See the package model card and [`backend/app/ml.py`](../../backend/app/ml.py).
