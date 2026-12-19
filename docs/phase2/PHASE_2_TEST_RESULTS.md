# Phase 2 execution results

Commands executed in the current cloud machine after extracting only `08_Final_Model_Package/` into `/tmp/phase2`:

```bash
/workspace/.claims-env/bin/python -m pip install xgboost tensorflow
/workspace/.claims-env/bin/python -m pip install 'scikit-learn==1.6.1'
/workspace/.claims-env/bin/python /tmp/phase2_check.py
```

Initial test with scikit-learn 1.10.0 failed while loading `_RemainderColsList`. After pinning 1.6.1, the test exited 0. Both packages passed SHA256 checks for listed files, module import, model and preprocessing initialization, synthetic prediction, probability range, risk score/category/priority/threshold consistency, missing `Age` rejection, and missing package failure. Tested output:

| Model | Raw probability | Decision probability | Risk score | Category | Priority | Threshold |
|---|---:|---:|---:|---|---|---:|
| XGBoost | 0.007749583106487989 | 0.007749583106487989 | 0.7749583106487989 | Low | Routine | 0.11645477 |
| Cost sensitive ANN | 0.0006262974929995835 | 0.0024060110302047094 | 0.24060110302047094 | Low | Routine | 0.12340949170261721 |

The synthetic input used 0 for numeric fields, Jan for both month fields and Unknown for remaining categorical fields, following package guidance. Invalid categorical and numeric values were not rejected by package code, so strict invalid input rejection is unverified and requires API validation. TensorFlow emitted a CUDA initialization warning and completed CPU inference.

Executed `/workspace/.claims-env/bin/python /tmp/phase2_invalid.py` with two deliberately invalid records per model. Results were `Age ACCEPTED` and `Month ACCEPTED` for both XGBoost and ANN. This fails the required invalid-input rejection check.

## Input validation fix verification

Command executed from the repository project directory:

```bash
PHASE2_PACKAGE_ROOT=/tmp/phase2/Insurance_Fraud_Detection/08_Final_Model_Package XDG_CACHE_HOME=/tmp/phase2-cache MPLCONFIGDIR=/tmp/phase2-mpl /workspace/.claims-env/bin/python -m unittest discover -s tests -p 'test_phase2*.py' -v
```

Result was exit code 0, `Ran 2 tests in 6.529s`, `OK`. The suite contains separate XGBoost and ANN tests. For each package, valid inference, null imputation, probability bounds, risk score, category, threshold and priority passed. Invalid Age and Deductible strings, unseen Month and Make values, missing and extra fields, infinity and NaN were rejected. These tests exercise the new wrapper. Earlier direct inference acceptance remains historically accurate.
