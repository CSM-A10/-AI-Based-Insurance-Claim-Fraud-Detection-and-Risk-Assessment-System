# Experimental design

## Experimental methodology

The seven experiments share saved splits and transformed feature names. Validation controls model, candidate and threshold decisions. Notebook 05 splits validation into 1,156 calibration-fit and 1,157 selection records (seed 42), avoiding fitting and choosing a calibrator on exactly the same observations. The overall model selection criterion is highest selection-partition average precision, with lower Brier as tie-breaker. A recall-oriented rule is chosen subject to a 20% validation workload cap. That cap is not a guarantee for new data.

## Traditional machine-learning experiments

Logistic Regression uses C=1, balanced class weights, lbfgs and max_iter=2000. Random Forest selects balanced class weights with 300 trees, max_depth=12, min_samples_leaf=5 and sqrt feature sampling. Both XGBoost variants use 350 trees, depth 4, learning rate .05, subsample/column fraction .85, min_child_weight=5, reg_lambda=2, hist trees and seed 42. Standard XGBoost uses scale_pos_weight=1; the weighted version uses 15.708978328173375. These configurations come from original model_training_configurations.json, not invented tuning.

## ANN experiments

The candidate architectures are compact (64/32 hidden units, dropout .2, L2 .0001, learning rate .001) and regularized (48/24, dropout .35, L2 .0005, learning rate .0005), batch size 256. Early stopping monitors validation loss with patience 8; learning-rate reduction uses patience 4 and factor .5. The baseline selects regularized architecture, SMOTENC selects compact. The final cost-sensitive configuration is compact with positive penalty 2, negative penalty 1, max_epochs 45 and recorded best epoch 15. Candidate histories must not be mislabeled as the final package’s single training run.

## SMOTENC oversampling

Oversampling is limited to training data and respects categorical feature groups before one-hot representation. Validation and test distributions remain unresampled. Synthetic minority examples interpolate an empirical training neighborhood; they are not independently observed fraud cases. The selected SMOTENC ANN has lower test AP than the baseline ANN in the final comparison, so oversampling is not claimed to improve every metric.

## Cost-sensitive learning

Loss weighting changes the relative contribution of fraud errors during learning. The archive contains a balanced-weight calculation (0: .5318289318, 1: 8.3544891641) and a later selected penalty configuration (negative 1, positive 2). The later configuration is the one associated with the selected cost-sensitive model; the two must not be conflated. This is the project’s central comparative research treatment, but the final results do not support a claim that it outperforms Standard XGBoost or the baseline ANN in test AP.

## Probability calibration

Original, Platt and isotonic probabilities are compared on validation-selection Brier, log loss and ten-bin equal-width ECE. For XGBoost, original Brier=.047080, log loss=.166004, ECE=.020070; Platt=.047200/.165616/.016925; isotonic=.047380/.174688/.014338. Original minimizes Brier, Platt log loss, isotonic ECE. Original XGBoost is selected and remains uncalibrated. The research ANN uses Platt scaling. Test reliability plots are labeled as test plots; they are not the selection evidence.

See [the full report](academic_research_report.md) and [verified figures](../results/verified/README.md).
