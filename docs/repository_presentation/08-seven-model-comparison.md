# Seven-model experiments

The research compares Logistic Regression, Random Forest, Standard XGBoost, class-weighted XGBoost, ANN baseline, ANN + SMOTENC and cost-sensitive ANN. The latest reconciled held-out results are preserved in [`final_test_metrics.csv`](../../research/results/verified/final_test_metrics.csv) and summarized in the root README.

Standard XGBoost is the overall selected deployment model because it has the strongest saved average-precision result in the documented comparison. Cost-sensitive ANN remains the central research comparator. Older reports are retained as historical evidence and are not silently mixed with the latest package-matched rows.
