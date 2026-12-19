# Cost-sensitive learning

The cost-sensitive ANN changes the learning penalty so errors on the fraud class receive greater emphasis than errors on the majority class. This is a research treatment intended to expose the trade-off between missed fraud and investigation workload.

Its final package uses its own preprocessing, neural network weights, Platt calibration and saved threshold. It must not inherit XGBoost preprocessing or configuration. The final comparison does not claim cost-sensitive ANN is the best overall model; it is preserved as the research model for independent inference and analysis.
