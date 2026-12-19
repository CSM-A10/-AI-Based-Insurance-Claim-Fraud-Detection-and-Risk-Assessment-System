# Cost-sensitive ANN deployment

The research package is `Research_Cost_Sensitive_ANN`, version 2.0.0. It includes the Keras model, its own fitted preprocessor, calibration artifact, inference module, metadata, requirements and hash manifest.

The backend uses Platt-calibrated probabilities and exact threshold `0.12340949170261721`. The ANN package is loaded independently and never receives XGBoost configuration. Its online explanation endpoint deliberately reports the documented unsupported state rather than fabricating SHAP values.
