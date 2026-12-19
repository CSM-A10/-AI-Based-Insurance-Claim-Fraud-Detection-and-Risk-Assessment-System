# Model artifact inventory

Source ZIP `Insurance_Fraud_Detection_Full_Project.zip` was inspected separately from the connected GitHub checkout. Paths below are relative to ZIP root `Insurance_Fraud_Detection/`. The GitHub checkout contains the Week 1 EDA project and none of these final packages.

| Item | ZIP path | ZIP status | GitHub status |
|---|---|---|---|
| Overall_Selected_Model package_metadata.json | `08_Final_Model_Package/Overall_Selected_Model/package_metadata.json` | AVAILABLE | MISSING |
| Overall_Selected_Model preprocessor.joblib | `08_Final_Model_Package/Overall_Selected_Model/preprocessor.joblib` | AVAILABLE | MISSING |
| Overall_Selected_Model inference_pipeline.py | `08_Final_Model_Package/Overall_Selected_Model/inference_pipeline.py` | AVAILABLE | MISSING |
| Overall_Selected_Model requirements.txt | `08_Final_Model_Package/Overall_Selected_Model/requirements.txt` | AVAILABLE | MISSING |
| Overall_Selected_Model INFERENCE_INSTRUCTIONS.txt | `08_Final_Model_Package/Overall_Selected_Model/INFERENCE_INSTRUCTIONS.txt` | AVAILABLE | MISSING |
| Overall_Selected_Model file_hashes.json | `08_Final_Model_Package/Overall_Selected_Model/file_hashes.json` | AVAILABLE | MISSING |
| Overall_Selected_Model xgboost_standard.joblib | `08_Final_Model_Package/Overall_Selected_Model/xgboost_standard.joblib` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN package_metadata.json | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/package_metadata.json` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN preprocessor.joblib | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/preprocessor.joblib` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN inference_pipeline.py | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/inference_pipeline.py` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN requirements.txt | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/requirements.txt` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN INFERENCE_INSTRUCTIONS.txt | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/INFERENCE_INSTRUCTIONS.txt` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN file_hashes.json | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/file_hashes.json` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN ann_cost_sensitive.keras | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/ann_cost_sensitive.keras` | AVAILABLE | MISSING |
| Research_Cost_Sensitive_ANN calibrators.joblib | `08_Final_Model_Package/Research_Cost_Sensitive_ANN/calibrators.joblib` | AVAILABLE | MISSING |
| API guidance | `08_Final_Model_Package/API_INTEGRATION_GUIDANCE.md` | AVAILABLE | MISSING |
| Evaluation reports | `07_Results_Reports/final_package_validation_report.json`, `07_Results_Reports/dual_model_package_validation.csv` | AVAILABLE | MISSING |
| Training data and checkpoints | `01_Data/`, `04_Models/ANN/` | NOT REQUIRED FOR DEPLOYMENT | MISSING |

All listed package files were checked against their packaged SHA256 manifest during local verification. The XGBoost package uses its original probability and requires no calibration artifact.
