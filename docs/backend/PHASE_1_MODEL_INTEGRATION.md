# Model integration

Both real packages were available in the supplied ZIP. The manifest-verifying importer was executed successfully into `/workspace/claims-artifacts-verified`, outside the Git repository. This directory is reusable in the current cloud workspace. Hosting must provision its own versioned artifact directory using the importer or verified artifact storage.

`overall_selected` maps to Overall_Selected_Model and Standard XGBoost, version 2.0.0, original uncalibrated probability, threshold 0.11645477. `research_ann` maps to Research_Cost_Sensitive_ANN, version 2.0.0, Platt calibration, threshold 0.12340949170261721. Each loads its own preprocessor and configuration through the existing `ValidatedFraudInference` wrapper. No original research file or verified test was changed.

The API validates numeric types with Pydantic and validates categorical membership through each actual fitted wrapper. Nulls reach the fitted imputers. Internal inference creates ClaimReportedSameNamedMonth. Model metadata endpoints publish observed category lists and exact ordered schema. Risk score, category and priority are returned from the original inference code. NaN in XGBoost's absent calibrated probability becomes JSON null.

TreeSHAP was executed successfully for XGBoost. It explains raw margin/log odds and names transformed features. Returned contributions are associations and must not be presented as causal proof. ANN explanations return HTTP 501 because the deployment package lacks a representative background artifact for a reliable explainer. No SHAP values are fabricated.
