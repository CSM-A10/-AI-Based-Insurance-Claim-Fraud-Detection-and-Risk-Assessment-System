from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path("/content/drive/MyDrive/Insurance_Fraud_Detection")
REPORTS = ROOT / "07_Results_Reports"
DATASET = ROOT / "01_Dataset" / "fraud_oracle.csv"

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

expected = {
    "dataset": DATASET,
    "split_archive": ROOT / "03_Preprocessing/model_ready_splits.npz",
    "split_metadata": ROOT / "03_Preprocessing/split_metadata.json",
    "split_manifest": ROOT / "03_Preprocessing/split_manifest.csv",
    "preprocessor": ROOT / "03_Preprocessing/preprocessor.joblib",
    "feature_names": ROOT / "03_Preprocessing/model_feature_names.json",
    "feature_groups": ROOT / "03_Preprocessing/feature_groups.json",
    "traditional_metadata": ROOT / "04_Models/Traditional_ML/traditional_ml_metadata.json",
    "ann_metadata": ROOT / "04_Models/ANN/ann_experiment_metadata.json",
    "ml_validation_metrics": REPORTS / "03_Traditional_ML/validation_metrics.csv",
    "ml_test_metrics": REPORTS / "03_Traditional_ML/final_test_metrics.csv",
    "ann_validation_metrics": REPORTS / "04_ANN/validation_metrics.csv",
    "ann_test_metrics": REPORTS / "04_ANN/final_test_metrics.csv",
    "calibration_selection": REPORTS / "05_Calibration_Risk/calibration_selection_comparison.csv",
    "calibration_test": REPORTS / "05_Calibration_Risk/final_test_calibration_comparison.csv",
    "calibration_methods": ROOT / "05_Calibration_Risk/selected_calibration_methods.json",
    "thresholds": ROOT / "05_Calibration_Risk/threshold_configurations.json",
    "risk_policy": ROOT / "05_Calibration_Risk/risk_model_policy.json",
    "final_comparison": REPORTS / "06_Final_Evaluation/final_seven_model_comparison.csv",
    "shap_importance": ROOT / "06_SHAP_Explainability/all_model_shap_importance.csv",
}
models = [
    "logistic_regression", "random_forest",
    "xgboost_standard", "xgboost_class_weighted",
    "ann_baseline", "ann_smotenc", "ann_cost_sensitive",
]
for model in models:
    if model.startswith("ann_"):
        expected[f"model_{model}"] = ROOT / "04_Models/ANN" / f"{model}.keras"
    else:
        expected[f"model_{model}"] = (
            ROOT / "04_Models/Traditional_ML" / f"{model}.joblib"
        )
    expected[f"calibrator_{model}"] = (
        ROOT / "05_Calibration_Risk" / f"{model}_calibrators.joblib"
    )

inventory = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "project": str(ROOT),
    "artifacts": {},
    "files_by_folder": {},
}
for name, path in expected.items():
    inventory["artifacts"][name] = {
        "path": str(path),
        "exists": path.is_file(),
        "size_bytes": path.stat().st_size if path.is_file() else None,
        "sha256": sha256(path) if path.is_file() else None,
    }
for folder in [
    "03_Preprocessing", "04_Models", "05_Calibration_Risk",
    "06_SHAP_Explainability", "07_Results_Reports",
]:
    base = ROOT / folder
    inventory["files_by_folder"][folder] = sorted(
        str(path.relative_to(ROOT))
        for path in base.rglob("*") if path.is_file()
    )

output = REPORTS / "final_packaging_artifact_inventory.json"
output.write_text(json.dumps(inventory, indent=2), encoding="utf-8")
missing = [
    name for name, item in inventory["artifacts"].items()
    if not item["exists"]
]
print("Inventory:", output)
print("Missing expected artifacts:", missing)
print("Serialized files were inventoried by path and hash only; none were loaded.")
