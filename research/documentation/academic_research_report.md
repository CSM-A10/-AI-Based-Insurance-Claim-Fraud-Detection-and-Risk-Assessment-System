# AI-Based Insurance Claim Fraud Detection and Risk Assessment Using Cost-Sensitive Learning, Probability Calibration and Explainable AI

Evidence-based consolidation of the supplied project; no retraining or new research-performance claims.

## 1. Abstract

This study evaluates seven classifiers for imbalanced automobile-insurance claim classification using 15,420 historical records. It compares conventional classifiers, baseline neural networks, training-only SMOTENC and a cost-sensitive ANN, then studies probability calibration, workload-constrained thresholds and SHAP. The validation-selected overall model is Standard XGBoost with original probabilities. On 2,313 held-out test records its saved operating threshold yields 83.61% accuracy, 20.39% fraud precision, 60.14% fraud recall and 0.2632 average precision. The packaged cost-sensitive ANN is the central comparative research model, not the best overall predictor. It uses Platt scaling and achieves 82.23% accuracy, 16.79% precision, 50.00% recall and 0.1729 AP at its saved threshold. These are historical-data estimates, not deployment guarantees.

## 2. Introduction

Insurance investigators face asymmetric costs: missed fraudulent claims and unnecessary investigation of genuine claims. A model should support prioritization while exposing uncertainty and workload. This project joins a comparative research workflow to a separate human-review application; software integration does not provide new evidence of predictive validity.

## 3. Problem statement

The observed target is FraudFound_P, with 14,497 class-0 and 923 class-1 records. Fraud prevalence is 5.9857%, about 15.7 genuine records per reported fraud. An always-genuine rule attains about 94% accuracy and detects no fraud. Consequently accuracy cannot be the sole selection criterion. Fraud precision measures the proportion of flagged records with the fraud label; recall measures capture of the minority class. F1 balances these, while average precision summarizes ranking quality over the precision–recall curve.

## 4. Research motivation

Oversampling and loss weighting offer different ways to address imbalance. Their influence on ranking, probability quality and operational thresholds is empirical, not guaranteed. A neural model may have higher recall at one threshold but greater false-positive burden or worse calibration. The motivation is to compare these tradeoffs under a shared data contract.

## 5. Research objectives

Compare seven model families/treatments on fixed saved splits; evaluate training-only SMOTENC and cost-sensitive ANN losses; select probability methods and workload-constrained thresholds using validation evidence; report held-out test performance; interpret model behavior with SHAP; and preserve reproducible deployment packages independently of research experiments.

## 6. Literature review

Gradient boosting provides flexible nonlinear supervised learning; the XGBoost implementation described by Chen and Guestrin [1] is the project’s strongest validation-ranked candidate. SMOTE and its mixed-feature implementation [2,3] synthesize minority training samples rather than supplying independent fraud evidence. SHAP [4] expresses additive feature attributions, while TreeExplainer [5] supports efficient explanations for tree models. These established methods motivate comparison; this project does not introduce a new boosting, oversampling or attribution algorithm.

## 7. Research gap

The project addresses a practical evaluation gap within this specific historical dataset: compare neural imbalance treatments alongside conventional models while jointly examining probability reliability, investigation workload and explanation. The evidence does not establish that this is a previously unstudied problem across the literature. Claims of algorithmic novelty or broad external superiority would exceed the available evidence.

## 8. Dataset description

The supplied fraud_oracle.csv was privately inspected: 15,420 rows, 33 columns, no pandas-recognized missing cells and Year values 1994, 1995 and 1996. Its SHA256 is 8b6aa59764ef4f8b058598d3e8f325ef3623f52f4b1cd4ef946baebb5ccfa9a6. Target counts were independently verified. The archive names the dataset but supplies no verified upstream licence or acquisition URL. Raw records and row-level derivatives are therefore withheld. An archive filename is not proof of redistribution permission.

## 9. Exploratory data analysis

The original EDA includes class frequencies, numerical distributions, categorical frequencies, missing-value reports, statistical tests and leakage reviews. Age and Deductible are treated as numeric inference inputs; numeric-looking policy codes remain categorical. Zero recognized missing values does not validate sentinel categories or zero ages. Original aggregate EDA evidence is retained under results/original/01_Dataset_Audit_EDA; figures 1–3 independently summarize class balance, missingness and Age.

## 10. Data preprocessing

Notebook 02 fits numerical median imputation and StandardScaler on training data only. Categorical fields use most-frequent imputation and OneHotEncoder(handle_unknown="ignore"). There are 29 raw inputs and one internally engineered feature, giving 30 preprocessor inputs and 157 transformed columns. Both deployment bundles retain their fitted preprocessors and exact feature order. The API adds strict type/category/extra-field validation; it does not refit or bypass imputation.

## 11. Leakage prevention

FraudFound_P is the outcome, PolicyNumber is a policy identifier, RepNumber is an identity/code shortcut, and NumberOfSuppliments may accrue after initial submission. All four are excluded from raw predictors. Split seed 42 produces 10,794 training, 2,313 validation and 2,313 test records. The split is stratified 70/30 followed by a stratified 50/50 split of the remainder. This is not a temporal split and does not demonstrate generalization to later years. Earlier runs exposed test results, so strict untouched-test claims are limited.

## 12. Feature engineering

ClaimReportedSameNamedMonth is Yes when normalized Month and MonthClaimed match, No otherwise, and missing when either is missing. This is a same-name indicator, not elapsed time; matching month names could span years. The feature is derived inside the existing inference pipeline. No customer-entered derived flag, claim amount, target or policy identifier is accepted as a predictor.

## 13. Experimental methodology

The seven experiments share saved splits and transformed feature names. Validation controls model, candidate and threshold decisions. Notebook 05 splits validation into 1,156 calibration-fit and 1,157 selection records (seed 42), avoiding fitting and choosing a calibrator on exactly the same observations. The overall model selection criterion is highest selection-partition average precision, with lower Brier as tie-breaker. A recall-oriented rule is chosen subject to a 20% validation workload cap. That cap is not a guarantee for new data.

## 14. Traditional machine-learning experiments

Logistic Regression uses C=1, balanced class weights, lbfgs and max_iter=2000. Random Forest selects balanced class weights with 300 trees, max_depth=12, min_samples_leaf=5 and sqrt feature sampling. Both XGBoost variants use 350 trees, depth 4, learning rate .05, subsample/column fraction .85, min_child_weight=5, reg_lambda=2, hist trees and seed 42. Standard XGBoost uses scale_pos_weight=1; the weighted version uses 15.708978328173375. These configurations come from original model_training_configurations.json, not invented tuning.

## 15. ANN experiments

The candidate architectures are compact (64/32 hidden units, dropout .2, L2 .0001, learning rate .001) and regularized (48/24, dropout .35, L2 .0005, learning rate .0005), batch size 256. Early stopping monitors validation loss with patience 8; learning-rate reduction uses patience 4 and factor .5. The baseline selects regularized architecture, SMOTENC selects compact. The final cost-sensitive configuration is compact with positive penalty 2, negative penalty 1, max_epochs 45 and recorded best epoch 15. Candidate histories must not be mislabeled as the final package’s single training run.

## 16. SMOTENC oversampling

Oversampling is limited to training data and respects categorical feature groups before one-hot representation. Validation and test distributions remain unresampled. Synthetic minority examples interpolate an empirical training neighborhood; they are not independently observed fraud cases. The selected SMOTENC ANN has lower test AP than the baseline ANN in the final comparison, so oversampling is not claimed to improve every metric.

## 17. Cost-sensitive learning

Loss weighting changes the relative contribution of fraud errors during learning. The archive contains a balanced-weight calculation (0: .5318289318, 1: 8.3544891641) and a later selected penalty configuration (negative 1, positive 2). The later configuration is the one associated with the selected cost-sensitive model; the two must not be conflated. This is the project’s central comparative research treatment, but the final results do not support a claim that it outperforms Standard XGBoost or the baseline ANN in test AP.

## 18. Probability calibration

Original, Platt and isotonic probabilities are compared on validation-selection Brier, log loss and ten-bin equal-width ECE. For XGBoost, original Brier=.047080, log loss=.166004, ECE=.020070; Platt=.047200/.165616/.016925; isotonic=.047380/.174688/.014338. Original minimizes Brier, Platt log loss, isotonic ECE. Original XGBoost is selected and remains uncalibrated. The research ANN uses Platt scaling. Test reliability plots are labeled as test plots; they are not the selection evidence.

## 19. Fraud risk assessment

Risk score is 100 times the model’s decision probability, which may be original or calibrated. Categories are Low below 30, Medium from 30 to below 60, High from 60 to below 80, and Critical from 80 to 100. Review uses probability >= the model-specific threshold; Routine otherwise. These categories and priorities are different concepts. The saved thresholds are .11645477 (XGBoost) and .12340949170261721 (ANN). No automatic claim rejection is implemented.

## 20. SHAP explainability

The original research includes global bars, beeswarm summaries and offline local explanations for several models, including ANN experiments. The deployed application reliably supports XGBoost TreeSHAP in raw-margin log-odds space. ANN online explanations remain unsupported because an approved deployment background artifact is absent. Historical ANN plots do not change that API limitation. Attributions are associative descriptions of a fitted model, not causal proof of fraud.

## 21. Comparative model evaluation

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

### Interpretation by model

| Experiment | Observed strength | Limitation at its selected test operating point |
|---|---|---|
| Logistic regression | Simple linear benchmark and transparent coefficients | Lowest AP (.1289) and minority recall (41.30%) among the final seven |
| Random forest | Nonlinear interactions improve AP over the linear baseline | 48.55% recall remains below both XGBoost variants |
| Standard XGBoost | Highest final AP (.2632) and recall (60.14%) in this comparison | Only20.39% precision;324 genuine records are flagged |
| Weighted XGBoost | AP (.2623) is close to standard boosting | Weighting does not dominate the unweighted model at its chosen threshold |
| ANN baseline | Best accuracy in this threshold-selected table (83.70%) | Ranking AP (.2123) trails boosting; accuracy does not establish superiority |
| ANN + SMOTENC | Demonstrates mixed-feature, training-only synthetic sampling | AP (.2042) and recall (52.90%) are below baseline ANN in this final run |
| Cost-sensitive ANN | Makes the loss-asymmetry experiment and its deployment independently inspectable | Final AP (.1729) and recall (50.00%) do not support a best-model claim |

Differences are descriptive estimates from this split. They are not significance tests or externally validated rankings. Threshold changes trade recall against false positives; reselecting on the final test set would bias the comparison.

## 22. Error analysis

At its selected threshold Standard XGBoost has TN=1,851, FP=324, FN=55 and TP=83. It flags 407 claims (17.60% workload). The final cost-sensitive ANN has TN=1,833, FP=342, FN=69 and TP=69, flagging 411 claims (17.77%). This reveals both missed-fraud risk and genuine-claim investigation burden. These errors should inform capacity and human review, not retrospective threshold changes based on test outcomes. No causal explanation for individual mistakes is established.

## 23. Research contributions

The contribution is an auditable comparative application of established methods, a consistent mixed-feature pipeline, a validation-driven calibration/threshold workflow, an explicit research-versus-overall-model distinction, and a tested handover to decision-support software. The source inventory, evidence reconciliation and immutable package manifests improve reproducibility. No new learning algorithm, universal fraud detector or confirmed real-world financial benefit is claimed.

## 24. Limitations and threats to validity

The data is historical (1994–1996), from one source with incomplete licensing/provenance documentation. Random stratification is not temporal/external validation. Repeated experimentation and previously inspected test outputs weaken strict one-shot holdout interpretations. Only 138 fraud cases occur in test. Selection-partition uncertainty, multiple comparisons, category drift and fairness have not been comprehensively assessed. Stale ANN reports coexist with later files and must be version-separated. Calibration can drift with prevalence. SHAP samples and figures do not characterize all future cases. Production multi-instance session coordination and contemporary validation are still required.

## 25. Conclusion

Within the saved validation procedure Standard XGBoost is the overall selected model. The cost-sensitive ANN remains a meaningful research comparator but does not dominate the final test metrics. A useful deliverable is not just a classification score: it includes provenance, calibrated-versus-original probability labels, workload-aware decisions, error analysis, human oversight and an independently verified software contract.

## 26. Future work

Obtain contemporary, lawfully reusable data; conduct temporal and external validation; quantify uncertainty across repeated seeds and sites; study investigator-capacity costs and group-level error burdens; monitor drift/calibration; add adjudicated labels for live performance estimation; and approve a representative background artifact before deploying ANN explanations. None of these is represented as completed.

## 27. References

1. Chen, T., and Guestrin, C. (2016). *XGBoost: A Scalable Tree Boosting System*. 22nd SIGKDD Conference on Knowledge Discovery and Data Mining. Bibliographic title/authors/venue/year verified against the [official XGBoost README](https://github.com/dmlc/xgboost#publications).
2. Chawla, N. V., Bowyer, K. W., Hall, L. O., and Kegelmeyer, W. P. (2002). *SMOTE: Synthetic Minority Over-sampling Technique*. Journal of Artificial Intelligence Research, pp. 321–357. Verified against the references in [imbalanced-learn's SMOTE/SMOTENC implementation](https://github.com/scikit-learn-contrib/imbalanced-learn/blob/master/imblearn/over_sampling/_smote/base.py).
3. Lemaître, G., Nogueira, F., and Aridas, C. K. (2017). *Imbalanced-learn: A Python Toolbox to Tackle the Curse of Imbalanced Datasets in Machine Learning*. Journal of Machine Learning Research 18(17), 1–5. Verified against the project's [official citation](https://github.com/scikit-learn-contrib/imbalanced-learn#citation).
4. Lundberg, S. M., and Lee, S.-I. (2017). *A Unified Approach to Interpreting Model Predictions*. Advances in Neural Information Processing Systems. Title, authors and year verified against the [official SHAP BibTeX](https://github.com/shap/shap/blob/master/docs/references/shap_nips.bib).
5. Lundberg, S. M., et al. (2020). *From local explanations to global understanding with explainable AI for trees*. Nature Machine Intelligence. Title, authors and year verified against [SHAP's TreeExplainer citation](https://github.com/shap/shap/blob/master/docs/references/tree_explainer.bib); the inconsistent pages field in that BibTeX is deliberately not reproduced.

These are sources actually consulted during consolidation. This is a focused methods review, not a systematic review of all insurance-fraud literature. No unverified DOI or publication claim is added. The calibration implementation is documented from the original notebooks; external calibration literature is not represented as having been independently bibliographically verified.

## 28. Reproducibility instructions

Use the original eight notebook filenames in their documented sequence. A workspace preparation script reconstructs the original numbered folder layout from the public source inventory without duplicating datasets in Git. Supply the lawfully obtained CSV privately, verify its hash, and execute on a copy. Original notebook cell sources are preserved; outputs are cleared because they can expose raw rows or stale runs. Training has not been rerun during Phase 4. Research environment snapshots and a historical requirements file are separate from the tested Python 3.12 inference environment. See training/README.md and the model package cards.
