# Backend dependency specification

The packages require NumPy, pandas, scikit-learn, joblib and either XGBoost or TensorFlow. Python 3.12 was used for successful local verification. The saved scikit-learn preprocessor was serialized with 1.6.1 and that exact version was used in the passing run. The packages do not pin versions. The passing local combination was Python 3.12.14, scikit-learn 1.6.1, XGBoost 3.4.1, TensorFlow 2.22.0, NumPy 2.5.5, pandas 3.1.2 and joblib 1.6.0. Pin and retest this combination in deployment. FastAPI and an ASGI server are future API dependencies. Notebook, SHAP, training and profiling libraries are not needed for inference.

Use one environment if the tested dependency versions coexist. If later deployment versions conflict, isolate the two model services. Never alter saved artifacts to resolve a dependency conflict.
