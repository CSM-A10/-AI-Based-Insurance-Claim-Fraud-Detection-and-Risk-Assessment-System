# Probability calibration

The project compares original probabilities, Platt scaling and isotonic regression using validation evidence. Standard XGBoost ships with original, uncalibrated probabilities because the saved selection retained that method. The cost-sensitive ANN ships with Platt scaling.

Calibration status is returned with prediction metadata so an uncalibrated XGBoost probability is not mislabeled. Brier score, log loss and expected calibration error are reported separately because each measures a different property and the lowest value is not shared by every method.
