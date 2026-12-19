# AI-Based Insurance Claim Fraud Detection and Risk Assessment System

## Research question
How do synthetic oversampling and cost-sensitive learning affect the performance, calibration and explainability of ANN-based automobile insurance fraud detection, compared with conventional machine-learning models?

## Dataset
Observed 15,420 rows and 33 columns.
Observed target counts: {0: 14497, 1: 923}.

## Experiments
7 experiments are listed in final_experiment_registry.json.

## Model selection
xgboost_standard was selected from validation evidence using: Highest validation average precision; lower validation Brier score breaks a tie.

## Package validation
PASSED

## Limitations
- The historical dataset may not represent modern claims.
- A risk score supports human investigation, not automatic denial.
- Earlier notebook runs have already exposed test results.
