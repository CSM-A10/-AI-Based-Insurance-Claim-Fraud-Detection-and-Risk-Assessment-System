# Class imbalance

Fraud prevalence in the audited data is approximately 5.99%. An always-genuine rule can look accurate while detecting no fraud, so the project reports fraud-class precision, recall, F1, average precision and workload alongside accuracy and ROC-AUC.

The experiments address imbalance through class weighting, training-only SMOTENC and cost-sensitive loss. Validation and test partitions remain untouched by oversampling. Each strategy is evaluated on its own documented operating threshold; the comparison should therefore be read as an operational trade-off study, not a claim that one treatment wins every metric.
