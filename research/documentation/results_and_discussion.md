# Results and discussion

## Probability calibration

Original, Platt and isotonic probabilities are compared on validation-selection Brier, log loss and ten-bin equal-width ECE. For XGBoost, original Brier=.047080, log loss=.166004, ECE=.020070; Platt=.047200/.165616/.016925; isotonic=.047380/.174688/.014338. Original minimizes Brier, Platt log loss, isotonic ECE. Original XGBoost is selected and remains uncalibrated. The research ANN uses Platt scaling. Test reliability plots are labeled as test plots; they are not the selection evidence.

## Comparative model evaluation

| Model | Accuracy | Fraud precision | Fraud recall | F1 | ROC-AUC | AP | Threshold |
|---|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 80.63% | 13.44% | 41.30% | 20.28% | 0.7729 | 0.1289 | 0.111677800 |
| Random Forest | 83.57% | 17.82% | 48.55% | 26.07% | 0.8079 | 0.2199 | 0.137715042 |
| Standard XGBoost | 83.61% | 20.39% | 60.14% | 30.46% | 0.8491 | 0.2632 | 0.116454770 |
| Class-weighted XGBoost | 83.53% | 19.85% | 57.97% | 29.57% | 0.8441 | 0.2623 | 0.133773681 |
| ANN baseline | 83.70% | 19.12% | 53.62% | 28.19% | 0.8180 | 0.2123 | 0.111452043 |
| ANN + SMOTENC | 82.62% | 17.80% | 52.90% | 26.64% | 0.7999 | 0.2042 | 0.106276417 |
| Cost-Sensitive ANN | 82.23% | 16.79% | 50.00% | 25.14% | 0.8050 | 0.1729 | 0.123409492 |

These are the latest saved test rows, independently checked against all_test_probabilities.csv. AP denotes sklearn average_precision_score, not trapezoidal PR-AUC. All models see the same 2,313 test labels, but have distinct validation-selected operating thresholds and probability methods. Exact fields, Brier/log loss and confusion counts are in results/verified/final_test_metrics.csv.

## Error analysis

At its selected threshold Standard XGBoost has TN=1,851, FP=324, FN=55 and TP=83. It flags 407 claims (17.60% workload). The final cost-sensitive ANN has TN=1,833, FP=342, FN=69 and TP=69, flagging 411 claims (17.77%). This reveals both missed-fraud risk and genuine-claim investigation burden. These errors should inform capacity and human review, not retrospective threshold changes based on test outcomes. No causal explanation for individual mistakes is established.

## Research contributions

The contribution is an auditable comparative application of established methods, a consistent mixed-feature pipeline, a validation-driven calibration/threshold workflow, an explicit research-versus-overall-model distinction, and a tested handover to decision-support software. The source inventory, evidence reconciliation and immutable package manifests improve reproducibility. No new learning algorithm, universal fraud detector or confirmed real-world financial benefit is claimed.

See [the full report](academic_research_report.md) and [verified figures](../results/verified/README.md).
