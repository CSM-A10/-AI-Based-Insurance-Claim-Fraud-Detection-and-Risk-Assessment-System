# Metric reconciliation

The primary comparison is `../results/original/06_Final_Evaluation/selected_method_seven_model_comparison.csv`, paired with saved `05_Calibration_Risk/all_test_probabilities.csv` in the private source archive. All seven accuracy, precision, recall, F1, ROC-AUC and AP values were independently recomputed and matched to 1e-10. Thresholds for both deployment models match package metadata exactly.

The original academic report contains an older ANN row: accuracy 84.61%, recall 48.55%, AP .184729, threshold .123596. Earlier prompt values include another ANN run (85.47% / 44.93% / .1784). Neither is the packaged final comparison. The latest ANN row is **82.230869%, 50.00% recall, .172893928985 AP**, threshold **.12340949170261721**, with Platt scaling. Original documents are retained under original/ as historical evidence, not silently corrected.

`ann_vs_traditional_ml_final_test.csv` includes default .5 thresholds. These are not the selected-threshold operating points. `final_seven_model_comparison.csv` mixes original and selected probability methods in twelve rows; the seven-row selected-method table is the appropriate comparison source.

Calibration selection uses 1,157 validation-selection records; reliability_bins.csv is generated from test data in Notebook 05. Brier, log loss and ECE measure different properties. AP is average precision, not trapezoidal integration of a PR curve. Exact confusion counts are recomputed from saved test probabilities, with 2,175 genuine and 138 fraud labels. No research output was retrained or improved to change these values.
