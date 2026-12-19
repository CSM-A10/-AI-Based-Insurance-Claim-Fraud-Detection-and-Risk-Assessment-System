# AI-Based Insurance Claim Fraud Detection and Risk Assessment System

Research report generated from saved project artifacts.

## Abstract

This report consolidates available results from seven fraud-classification experiments. Quantitative conclusions below are included only where saved execution artifacts are available.

## Introduction

The system estimates fraud risk to prioritize human claim review.

## Problem statement

Fraud is a minority outcome. Useful evaluation must consider missed fraud, false alarms, probability reliability and investigation capacity.

## Research question

How do synthetic oversampling and cost-sensitive learning affect the performance, calibration and explainability of ANN-based automobile insurance fraud detection, compared with conventional machine-learning models?

## Research objectives

Compare conventional ML, ANN oversampling and cost-sensitive training; evaluate calibration, operational prioritization and explanations.

## Dataset description

{
  "rows": 15420,
  "columns": 33,
  "target_counts": {
    "0": 14497,
    "1": 923
  },
  "sha256": "8b6aa59764ef4f8b058598d3e8f325ef3623f52f4b1cd4ef946baebb5ccfa9a6",
  "historical_period": "Approximately 1994\u20131996 per project context; verify against original dataset provenance."
}

## Exploratory data analysis summary

{
  "status": "COMPLETED_AND_VALIDATED",
  "shape": [
    15420,
    33
  ],
  "duplicate_rows": 0
}

## Data preprocessing methodology

{
  "status": "PREPROCESSING_VALIDATED_WITH_DOMAIN_REVIEW_PENDING",
  "split_report": [
    {
      "split": "train",
      "records": 10794,
      "fraction_of_dataset": 0.7,
      "genuine_count": 10148,
      "fraud_count": 646,
      "fraud_percent": 5.984806373911432
    },
    {
      "split": "validation",
      "records": 2313,
      "fraction_of_dataset": 0.15,
      "genuine_count": 2174,
      "fraud_count": 139,
      "fraud_percent": 6.009511456982274
    },
    {
      "split": "test",
      "records": 2313,
      "fraction_of_dataset": 0.15,
      "genuine_count": 2175,
      "fraud_count": 138,
      "fraud_percent": 5.966277561608301
    }
  ],
  "configuration": {
    "fit_split": "train only",
    "numeric_columns": [
      "Age",
      "Deductible"
    ],
    "numeric_imputation": "training median",
    "numeric_scaling": "StandardScaler fitted on training data",
    "categorical_columns": [
      "Month",
      "WeekOfMonth",
      "DayOfWeek",
      "Make",
      "AccidentArea",
      "DayOfWeekClaimed",
      "MonthClaimed",
      "WeekOfMonthClaimed",
      "Sex",
      "MaritalStatus",
      "Fault",
      "PolicyType",
      "VehicleCategory",
      "VehiclePrice",
      "DriverRating",
      "Days_Policy_Accident",
      "Days_Policy_Claim",
      "PastNumberOfClaims",
      "AgeOfVehicle",
      "AgeOfPolicyHolder",
      "PoliceReportFiled",
      "WitnessPresent",
      "AgentType",
      "AddressChange_Claim",
      "NumberOfCars",
      "Year",
      "BasePolicy",
      "ClaimReportedSameNamedMonth"
    ],
    "categorical_imputation": "training most frequent",
    "categorical_encoding": "OneHotEncoder(handle_unknown='ignore')",
    "ordinal_columns": [],
    "input_feature_count": 30,
    "output_feature_count": 157
  }
}

## Feature engineering

[
  {
    "feature": "ClaimReportedSameNamedMonth",
    "source_columns": [
      "Month",
      "MonthClaimed"
    ],
    "definition": "Yes when normalized accident and claimed month names match; No otherwise; missing when either source is missing.",
    "reason": "A limited claim-timing indicator available at claim submission.",
    "limitation": "Same named month is not an elapsed-time measure and may span different years."
  }
]

## Class imbalance problem

Observed target counts in the canonical CSV: {0: 14497, 1: 923}. Accuracy alone is insufficient for minority fraud detection.

## Traditional machine-learning methodology

Logistic Regression, Random Forest, standard XGBoost and class-weighted XGBoost used the saved Notebook 02 split.

## ANN methodology

Baseline, SMOTENC and weighted-loss ANN experiments used the same saved feature schema and validation data.

## SMOTENC methodology

Synthetic oversampling was restricted to training data and treated categorical variables separately from numeric measurements.

## Cost-sensitive learning methodology

Weighted binary cross-entropy penalized minority-class errors using training-derived class weights.

## Model evaluation methodology

Validation controlled model and threshold selection. Held-out test results were reserved for reporting. Metrics include average precision, ROC-AUC, recall, precision, MCC, Brier score and workload.

## Calibration methodology

{
  "methods": "Platt scaling and isotonic regression",
  "selection": {
    "logistic_regression": "platt",
    "random_forest": "platt",
    "xgboost_standard": "original",
    "xgboost_class_weighted": "platt",
    "ann_baseline": "original",
    "ann_smotenc": "platt",
    "ann_cost_sensitive": "platt"
  }
}

## Risk assessment methodology

RiskScore = calibrated fraud probability × 100. Proposed categories are operational aids, not validated fraud boundaries.

## SHAP explainability methodology

Available SHAP artifacts describe model behavior, not causation. Top-feature table:

| model              | feature                                    |   mean_absolute_shap |   rank_within_model |
|:-------------------|:-------------------------------------------|---------------------:|--------------------:|
| ann_baseline       | categorical__Fault_Third Party             |           0.0126539  |                   1 |
| ann_baseline       | categorical__Fault_Policy Holder           |           0.0111494  |                   2 |
| ann_baseline       | categorical__PolicyType_Sedan - Liability  |           0.0101788  |                   3 |
| ann_baseline       | categorical__BasePolicy_Liability          |           0.0101395  |                   4 |
| ann_baseline       | categorical__PolicyType_Sedan - All Perils |           0.00813676 |                   5 |
| ann_baseline       | categorical__BasePolicy_Collision          |           0.0072566  |                   6 |
| ann_baseline       | categorical__BasePolicy_All Perils         |           0.00567887 |                   7 |
| ann_baseline       | categorical__AgeOfVehicle_more than 7      |           0.00500928 |                   8 |
| ann_baseline       | categorical__AgeOfPolicyHolder_31 to 35    |           0.0041798  |                   9 |
| ann_baseline       | categorical__AgeOfVehicle_7 years          |           0.00385669 |                  10 |
| ann_cost_sensitive | categorical__Fault_Third Party             |           0.0837152  |                   1 |
| ann_cost_sensitive | categorical__BasePolicy_Liability          |           0.0523017  |                   2 |
| ann_cost_sensitive | categorical__PolicyType_Sedan - Liability  |           0.040385   |                   3 |
| ann_cost_sensitive | categorical__Fault_Policy Holder           |           0.0366388  |                   4 |
| ann_cost_sensitive | categorical__VehicleCategory_Sport         |           0.0341123  |                   5 |
| ann_cost_sensitive | categorical__BasePolicy_All Perils         |           0.0227692  |                   6 |
| ann_cost_sensitive | categorical__PolicyType_Sedan - Collision  |           0.0183327  |                   7 |
| ann_cost_sensitive | categorical__AgeOfPolicyHolder_31 to 35    |           0.0177031  |                   8 |
| ann_cost_sensitive | categorical__MaritalStatus_Married         |           0.0147623  |                   9 |
| ann_cost_sensitive | categorical__Year_1994                     |           0.0144758  |                  10 |
| ann_smotenc        | categorical__Fault_Third Party             |           0.0438481  |                   1 |
| ann_smotenc        | categorical__Fault_Policy Holder           |           0.0297085  |                   2 |
| ann_smotenc        | categorical__BasePolicy_Liability          |           0.0254744  |                   3 |
| ann_smotenc        | categorical__BasePolicy_All Perils         |           0.022321   |                   4 |
| ann_smotenc        | categorical__VehicleCategory_Sedan         |           0.0195722  |                   5 |
| ann_smotenc        | categorical__Year_1995                     |           0.0179527  |                   6 |
| ann_smotenc        | categorical__VehicleCategory_Sport         |           0.0170729  |                   7 |
| ann_smotenc        | categorical__PolicyType_Sedan - Liability  |           0.0152502  |                   8 |
| ann_smotenc        | categorical__WeekOfMonth_1                 |           0.0144021  |                   9 |
| ann_smotenc        | categorical__BasePolicy_Collision          |           0.0140871  |                  10 |

## Experimental results

| model                  | family         | probability_method   | threshold_strategy             |   selected_threshold |   accuracy |   precision |   recall |       f1 |   roc_auc |   average_precision |      mcc |   brier_score |   log_loss |   false_positive_rate |   fraud_capture_rate |   investigation_workload |   claims_flagged |   false_positive |   false_negative |
|:-----------------------|:---------------|:---------------------|:-------------------------------|---------------------:|-----------:|------------:|---------:|---------:|----------:|--------------------:|---------:|--------------:|-----------:|----------------------:|---------------------:|-------------------------:|-----------------:|-----------------:|-----------------:|
| logistic_regression    | Traditional ML | platt                | recall_with_20pct_workload_cap |             0.111678 |   0.806312 |    0.134434 | 0.413043 | 0.202847 |  0.772907 |            0.128881 | 0.149557 |     0.055744  |   0.200705 |              0.168736 |             0.413043 |                 0.183312 |              424 |              367 |               81 |
| random_forest          | Traditional ML | platt                | recall_with_20pct_workload_cap |             0.137715 |   0.835711 |    0.178191 | 0.485507 | 0.2607   |  0.807923 |            0.219892 | 0.220475 |     0.0511805 |   0.187066 |              0.142069 |             0.485507 |                 0.162559 |              376 |              309 |               71 |
| xgboost_standard       | Traditional ML | original             | recall_with_20pct_workload_cap |             0.116455 |   0.836144 |    0.203931 | 0.601449 | 0.304587 |  0.849052 |            0.263223 | 0.281458 |     0.0494123 |   0.175627 |              0.148966 |             0.601449 |                 0.175962 |              407 |              324 |               55 |
| xgboost_class_weighted | Traditional ML | platt                | recall_with_20pct_workload_cap |             0.133774 |   0.835279 |    0.198511 | 0.57971  | 0.295749 |  0.844141 |            0.262316 | 0.269267 |     0.049651  |   0.177119 |              0.148506 |             0.57971  |                 0.174233 |              403 |              323 |               58 |
| ann_baseline           | ANN            | original             | recall_with_20pct_workload_cap |             0.111452 |   0.837008 |    0.191214 | 0.536232 | 0.281905 |  0.817974 |            0.212288 | 0.24896  |     0.051643  |   0.189657 |              0.143908 |             0.536232 |                 0.167315 |              387 |              313 |               64 |
| ann_smotenc            | ANN            | platt                | recall_with_20pct_workload_cap |             0.106276 |   0.8262   |    0.178049 | 0.528986 | 0.266423 |  0.799853 |            0.20419  | 0.231995 |     0.0523133 |   0.192864 |              0.154943 |             0.528986 |                 0.177259 |              410 |              337 |               65 |
| ann_cost_sensitive     | ANN            | platt                | recall_with_20pct_workload_cap |             0.123596 |   0.846087 |    0.190341 | 0.485507 | 0.273469 |  0.802612 |            0.184729 | 0.233745 |     0.0523974 |   0.191632 |              0.131034 |             0.485507 |                 0.152183 |              352 |              285 |               71 |

## Comparative analysis

Interpret the table above across fraud capture, false positives, calibration and workload. Any unavailable metric remains pending.

## Final model selection rationale

{
  "status": "validation_selected",
  "model_id": "xgboost_standard",
  "calibration_method": "original",
  "threshold_strategy": "recall_with_20pct_workload_cap",
  "threshold": 0.11645477,
  "validation_average_precision": 0.3603324892611989,
  "validation_brier_score": 0.047080201922412,
  "criterion": "Highest calibration-selection validation average precision; lower Brier breaks a tie.",
  "test_metrics_used_for_selection": false,
  "trade_off": "A 20% investigation workload cap bounds the recall-oriented decision rule."
}

## Operational implications

Predictions should guide human investigation. Monitoring, data-quality checks and calibration review are required before operational use.

## Limitations

The historical 1994–1996 period limits modern generalization. Synthetic samples are not new fraud evidence. SHAP is non-causal. External modern validation is still needed.

## Ethical considerations

Review false-positive burdens and potential disparate effects. Do not automatically reject claims using risk scores.

## Conclusion

The selected model and observed results are recorded above when available. Package readiness depends on the executed validation report.

## Future work

Validate on modern claims, monitor drift and calibration, and study investigator workload and group fairness.

## References

Pending: add only sources actually consulted and verified for the final submission.
