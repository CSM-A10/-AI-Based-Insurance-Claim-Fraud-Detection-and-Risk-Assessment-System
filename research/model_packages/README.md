# Authoritative model packages

Two self-contained packages are the single deployment source used by the application and CI. Set MODEL_ROOT to this directory. They are not duplicated into backend/ or another artifact tree. Small shared preprocessing files intentionally appear inside each independently verified package because each manifest requires a self-contained bundle.

| Directory | Purpose | Probability | Threshold | Version |
|---|---|---|---:|---|
| Overall_Selected_Model | Standard XGBoost, validation-selected overall | Original, uncalibrated | 0.11645477 | 2.0.0 |
| Research_Cost_Sensitive_ANN | Cost-sensitive ANN research comparator | Platt-scaled | 0.12340949170261721 | 2.0.0 |

All 13 manifest-listed deployment files match the authoritative archive. The original inference modules are permissive about extra fields and unknown one-hot categories. The application's `src/phase2_input_validation.py` wrapper rejects missing/extra keys, invalid/non-finite numeric values and unseen fitted categories; nulls pass through fitted imputers. Always use that wrapper for API inference.

Project-authored weights are distributed as research artifacts at the user's publishing direction. No separate third-party model licence was present in the archive. This is not a grant to redistribute the underlying dataset or a legal certification of dataset provenance. Review the dataset policy before commercial or external use. Never deserialize untrusted joblib/pickle artifacts.
