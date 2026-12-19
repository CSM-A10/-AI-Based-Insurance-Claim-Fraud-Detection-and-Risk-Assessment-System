# Verified figures and provenance

Generated from saved evidence, without retraining. Validation and test figures are explicitly distinguished. Row-level source files remain private because dataset redistribution rights are unverified.

## Figure 1. Historical target distribution

![Historical target distribution](01_class_distribution.png)

All 15,420 historical records; aggregate counts independently checked.

**Source in original ZIP:** `01_Dataset/fraud_oracle.csv`.

**Interpretation:** Fraud prevalence is 5.99%; an always-genuine prediction attains about 94% accuracy but zero fraud recall.

## Figure 2. CSV missing-value audit

![CSV missing-value audit](02_missing_values.png)

Pandas-recognized missing cells, before semantic data-quality corrections.

**Source in original ZIP:** `01_Dataset/fraud_oracle.csv`.

**Interpretation:** Zero missing cells does not establish that sentinel or ambiguous category values are meaningful.

## Figure 3. Recorded driver age distribution

![Recorded driver age distribution](03_age_distribution.png)

Aggregate histogram of original Age values.

**Source in original ZIP:** `01_Dataset/fraud_oracle.csv`.

**Interpretation:** The low end includes potentially ambiguous zero ages; domain review remains necessary.

## Figure 4. Accuracy on held-out test data

![Accuracy on held-out test data](comparison_accuracy.png)

2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.

**Source in original ZIP:** `07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv`.

**Interpretation:** Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.

## Figure 5. Fraud precision on held-out test data

![Fraud precision on held-out test data](comparison_precision.png)

2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.

**Source in original ZIP:** `07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv`.

**Interpretation:** Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.

## Figure 6. Fraud recall on held-out test data

![Fraud recall on held-out test data](comparison_recall.png)

2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.

**Source in original ZIP:** `07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv`.

**Interpretation:** Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.

## Figure 7. Fraud F1 on held-out test data

![Fraud F1 on held-out test data](comparison_f1.png)

2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.

**Source in original ZIP:** `07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv`.

**Interpretation:** Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.

## Figure 8. Average precision (AP) on held-out test data

![Average precision (AP) on held-out test data](comparison_average_precision.png)

2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.

**Source in original ZIP:** `07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv`.

**Interpretation:** Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.

## Figure 9. ROC-AUC on held-out test data

![ROC-AUC on held-out test data](comparison_roc_auc.png)

2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.

**Source in original ZIP:** `07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv`.

**Interpretation:** Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.

## Figure 10. Test confusion matrices at selected thresholds

![Test confusion matrices at selected thresholds](confusion_matrices.png)

Counts are recomputed from saved probabilities without retraining; TN/FP/FN/TP also appear in final_test_metrics.csv.

**Source in original ZIP:** `05_Calibration_Risk/all_test_probabilities.csv + saved selected thresholds`.

**Interpretation:** False positives create investigation burden; false negatives represent missed reported fraud.

## Figure 11. ROC curves on held-out test data

![ROC curves on held-out test data](curve_ROC.png)

Saved probability curves; no model refit. Aggregate curve coordinates are provided.

**Source in original ZIP:** `05_Calibration_Risk/all_test_probabilities.csv`.

**Interpretation:** PR behavior directly reflects minority-class precision/recall tradeoffs; the selected operating point is only one point on a curve.

## Figure 12. PR curves on held-out test data

![PR curves on held-out test data](curve_PR.png)

Saved probability curves; no model refit. Aggregate curve coordinates are provided.

**Source in original ZIP:** `05_Calibration_Risk/all_test_probabilities.csv`.

**Interpretation:** PR behavior directly reflects minority-class precision/recall tradeoffs; the selected operating point is only one point on a curve.

## Figure 13. Recorded ANN training and validation histories

![Recorded ANN training and validation histories](ann_histories.png)

Historical candidate-run logs, not a claim that every curve corresponds to the final packaged ANN.

**Source in original ZIP:** `07_Results_Reports/04_ANN/ann_training_histories.csv`.

**Interpretation:** Training/validation divergence motivates early stopping; candidate history must be matched to its architecture and run.

## Figure 14. XGBoost validation-selection Brier score

![XGBoost validation-selection Brier score](calibration_brier_score.png)

1,157 validation-selection records; lower is better, each metric assesses a different aspect.

**Source in original ZIP:** `07_Results_Reports/05_Calibration_Risk/calibration_selection_comparison.csv`.

**Interpretation:** Original minimizes Brier, Platt minimizes log loss, and isotonic minimizes ECE; no method is universally best.

## Figure 15. XGBoost validation-selection Log loss

![XGBoost validation-selection Log loss](calibration_log_loss.png)

1,157 validation-selection records; lower is better, each metric assesses a different aspect.

**Source in original ZIP:** `07_Results_Reports/05_Calibration_Risk/calibration_selection_comparison.csv`.

**Interpretation:** Original minimizes Brier, Platt minimizes log loss, and isotonic minimizes ECE; no method is universally best.

## Figure 16. XGBoost validation-selection ECE (10 equal-width bins)

![XGBoost validation-selection ECE (10 equal-width bins)](calibration_ece_10_equal_width.png)

1,157 validation-selection records; lower is better, each metric assesses a different aspect.

**Source in original ZIP:** `07_Results_Reports/05_Calibration_Risk/calibration_selection_comparison.csv`.

**Interpretation:** Original minimizes Brier, Platt minimizes log loss, and isotonic minimizes ECE; no method is universally best.

## Figure 17. XGBoost test reliability diagram

![XGBoost test reliability diagram](reliability.png)

Notebook 05 constructs these bins from y_test; this figure is test evidence, not calibration-selection validation.

**Source in original ZIP:** `07_Results_Reports/05_Calibration_Risk/reliability_bins.csv`.

**Interpretation:** Sparse high-probability bins can be unstable; compare probability quality across several metrics.

## Figure 18. Original XGBoost global SHAP importance

![Original XGBoost global SHAP importance](shap_global.png)

Original saved research explanation sample; consult explainer metadata for output space.

**Source in original ZIP:** `06_SHAP_Explainability/all_model_shap_importance.csv`.

**Interpretation:** Importance describes model associations, not causal effects or proof of fraud.

## Figure 19. Saved selected-model risk distribution

![Saved selected-model risk distribution](risk_distribution.png)

Historical test-set operational categories, not live application counts.

**Source in original ZIP:** `07_Results_Reports/05_Calibration_Risk/risk_category_distribution.csv`.

**Interpretation:** Risk bands differ from the model-specific Review threshold; low category does not imply genuine status.

## Original SHAP summary plots

The original seven-model summary/beeswarm plots are retained under ../../explainability/. These are historical research outputs, including offline ANN explanations; they do not establish ANN explanation support in the application. Local row-level waterfall figures and SHAP samples are withheld.


## Figure20. Archived XGBoost SHAP summary

![Original XGBoost SHAP beeswarm](../../explainability/xgboost_standard_beeswarm.png)

Source:06_SHAP_Explainability/xgboost_standard_beeswarm.png, original notebook06. The horizontal axis shows signed SHAP impact; rows are transformed features and color indicates feature values as shown in the original legend. This archived figure remains unchanged and is separate from the19 newly generated aggregate figures. Model associations are not causal evidence and do not enable online ANN SHAP.
