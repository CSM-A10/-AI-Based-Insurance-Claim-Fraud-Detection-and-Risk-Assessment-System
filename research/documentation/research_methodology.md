# Research methodology

## Problem statement

The observed target is FraudFound_P, with 14,497 class-0 and 923 class-1 records. Fraud prevalence is 5.9857%, about 15.7 genuine records per reported fraud. An always-genuine rule attains about 94% accuracy and detects no fraud. Consequently accuracy cannot be the sole selection criterion. Fraud precision measures the proportion of flagged records with the fraud label; recall measures capture of the minority class. F1 balances these, while average precision summarizes ranking quality over the precision–recall curve.

## Research motivation

Oversampling and loss weighting offer different ways to address imbalance. Their influence on ranking, probability quality and operational thresholds is empirical, not guaranteed. A neural model may have higher recall at one threshold but greater false-positive burden or worse calibration. The motivation is to compare these tradeoffs under a shared data contract.

## Research objectives

Compare seven model families/treatments on fixed saved splits; evaluate training-only SMOTENC and cost-sensitive ANN losses; select probability methods and workload-constrained thresholds using validation evidence; report held-out test performance; interpret model behavior with SHAP; and preserve reproducible deployment packages independently of research experiments.

## Data preprocessing

Notebook 02 fits numerical median imputation and StandardScaler on training data only. Categorical fields use most-frequent imputation and OneHotEncoder(handle_unknown="ignore"). There are 29 raw inputs and one internally engineered feature, giving 30 preprocessor inputs and 157 transformed columns. Both deployment bundles retain their fitted preprocessors and exact feature order. The API adds strict type/category/extra-field validation; it does not refit or bypass imputation.

## Leakage prevention

FraudFound_P is the outcome, PolicyNumber is a policy identifier, RepNumber is an identity/code shortcut, and NumberOfSuppliments may accrue after initial submission. All four are excluded from raw predictors. Split seed 42 produces 10,794 training, 2,313 validation and 2,313 test records. The split is stratified 70/30 followed by a stratified 50/50 split of the remainder. This is not a temporal split and does not demonstrate generalization to later years. Earlier runs exposed test results, so strict untouched-test claims are limited.

## Feature engineering

ClaimReportedSameNamedMonth is Yes when normalized Month and MonthClaimed match, No otherwise, and missing when either is missing. This is a same-name indicator, not elapsed time; matching month names could span years. The feature is derived inside the existing inference pipeline. No customer-entered derived flag, claim amount, target or policy identifier is accepted as a predictor.

## Experimental methodology

The seven experiments share saved splits and transformed feature names. Validation controls model, candidate and threshold decisions. Notebook 05 splits validation into 1,156 calibration-fit and 1,157 selection records (seed 42), avoiding fitting and choosing a calibrator on exactly the same observations. The overall model selection criterion is highest selection-partition average precision, with lower Brier as tie-breaker. A recall-oriented rule is chosen subject to a 20% validation workload cap. That cap is not a guarantee for new data.

See [the full report](academic_research_report.md) and [verified figures](../results/verified/README.md).
