# ann_cost_sensitive — model card

Role: research_cost_sensitive_ann. Version 2.0.0. Probability method `platt`. Exact threshold `0.12340949170261721`. This metadata, not a rounded value copied from a paper, controls inference.

Intended use: experimental automobile-claim investigation support. Not proof of fraud, autonomous denial, or validated modern underwriting. Historical training data spans 1994–1996; external and fairness validation are outstanding.

Input: exactly 29 ordered raw fields from package_metadata.json; Age/Deductible finite numbers or null, all others supported fitted categories or null. Numeric median imputation/scaling and categorical most-frequent imputation/one-hot encoding yield 157 transformed features. ClaimReportedSameNamedMonth is internal. The API does not accept claim amount, target or policy identifier as predictors.

Output: original probability, decision probability, risk score (100 × decision probability), category, saved threshold, Review/Routine priority, package identifier/version and calibration status. Decision probability uses Platt scaling. Online ANN SHAP is explicitly unsupported; historical offline plots do not enable it.

Evaluation: consult ../../documentation/METRIC_RECONCILIATION.md and ../../results/verified/final_test_metrics.csv for package-matched held-out test evidence. A model-specific low threshold prioritizes recall/workload; it is distinct from the 30/60/80 risk bands. Preserve all original weights, thresholds, preprocessing and file_hashes.json. Run scripts/validation/repository_quality.py from repository root to check integrity.
