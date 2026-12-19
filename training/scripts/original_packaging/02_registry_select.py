from pathlib import Path
import json
import pandas as pd

ROOT = Path("/content/drive/MyDrive/Insurance_Fraud_Detection")
REPORTS = ROOT / "07_Results_Reports"
CAL = ROOT / "05_Calibration_Risk"
INVENTORY = REPORTS / "final_packaging_artifact_inventory.json"

if not INVENTORY.is_file():
    raise FileNotFoundError(f"Run discovery first: {INVENTORY}")
inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))

experiments = {
    "logistic_regression": ("Logistic Regression", "Traditional ML", "class-weighted baseline"),
    "random_forest": ("Random Forest", "Traditional ML", "class-weight investigation"),
    "xgboost_standard": ("Standard XGBoost", "Traditional ML", "natural training distribution"),
    "xgboost_class_weighted": ("Class-weighted XGBoost", "Traditional ML", "training-derived positive weight"),
    "ann_baseline": ("ANN Baseline", "ANN", "original imbalanced training data"),
    "ann_smotenc": ("ANN + SMOTENC", "ANN", "training-only categorical-aware oversampling"),
    "ann_cost_sensitive": ("ANN + weighted BCE", "ANN", "training-only cost-sensitive loss"),
}

def read_csv_if_exists(path):
    return pd.read_csv(path) if path.is_file() else pd.DataFrame()

def read_json_if_exists(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

ml_val = read_csv_if_exists(REPORTS / "03_Traditional_ML/validation_metrics.csv")
ml_test = read_csv_if_exists(REPORTS / "03_Traditional_ML/final_test_metrics.csv")
ann_val = read_csv_if_exists(REPORTS / "04_ANN/validation_metrics.csv")
ann_test = read_csv_if_exists(REPORTS / "04_ANN/final_test_metrics.csv")
cal_val = read_csv_if_exists(REPORTS / "05_Calibration_Risk/calibration_selection_comparison.csv")
cal_test = read_csv_if_exists(REPORTS / "05_Calibration_Risk/final_test_calibration_comparison.csv")
ml_config = read_json_if_exists(REPORTS / "03_Traditional_ML/model_training_configurations.json")
ann_config = read_json_if_exists(ROOT / "04_Models/ANN/selected_ann_configurations.json")
feature_names = read_json_if_exists(ROOT / "03_Preprocessing/model_feature_names.json")
split_metadata = read_json_if_exists(ROOT / "03_Preprocessing/split_metadata.json")
methods = read_json_if_exists(CAL / "selected_calibration_methods.json")
thresholds = read_json_if_exists(CAL / "threshold_configurations.json")

def metric_record(frame, model, threshold_kind="default_0_5"):
    if frame.empty or "experiment" not in frame:
        return {}
    rows = frame.loc[frame["experiment"] == model]
    if "threshold_kind" in rows:
        rows = rows.loc[rows["threshold_kind"] == threshold_kind]
    return rows.iloc[0].to_dict() if len(rows) else {}

registry = []
for model, (label, family, approach) in experiments.items():
    val = metric_record(ann_val if family == "ANN" else ml_val, model)
    test = metric_record(ann_test if family == "ANN" else ml_test, model)
    path_info = inventory["artifacts"][f"model_{model}"]
    config = (
        ann_config.get(model)
        if family == "ANN" and isinstance(ann_config, dict)
        else next(
            (item.get("configuration") for item in ml_config
             if item.get("experiment") == model), None
        ) if isinstance(ml_config, list) else None
    )
    calibration_method = methods.get(model)
    selected_cal_val = {}
    selected_cal_test = {}
    if calibration_method and not cal_val.empty:
        rows = cal_val.loc[
            (cal_val["model"] == model)
            & (cal_val["method"] == calibration_method)
        ]
        if len(rows):
            selected_cal_val = rows.iloc[0].to_dict()
    if calibration_method and not cal_test.empty:
        rows = cal_test.loc[
            (cal_test["model"] == model)
            & (cal_test["method"] == calibration_method)
        ]
        if len(rows):
            selected_cal_test = rows.iloc[0].to_dict()
    registry.append({
        "experiment_id": model,
        "model_name": label,
        "model_type": family,
        "training_approach": approach,
        "configuration": config,
        "seed": 42,
        "split_metadata": split_metadata or None,
        "feature_count": len(feature_names) if isinstance(feature_names, list) else None,
        "feature_order": feature_names if isinstance(feature_names, list) else None,
        "validation_metrics": val or None,
        "test_metrics": test or None,
        "calibration_validation_metrics": selected_cal_val or None,
        "calibration_test_metrics": selected_cal_test or None,
        "model_path": path_info["path"] if path_info["exists"] else None,
        "model_sha256": path_info["sha256"],
        "calibration_method": calibration_method,
        "selected_thresholds": thresholds.get(model),
        "status": "available" if path_info["exists"] else "model artifact missing",
    })

registry_json = REPORTS / "final_experiment_registry.json"
registry_csv = REPORTS / "final_experiment_registry.csv"
registry_json.write_text(json.dumps(registry, indent=2, default=str), encoding="utf-8")
flat = pd.DataFrame([
    {
        "experiment_id": item["experiment_id"],
        "model_name": item["model_name"],
        "model_type": item["model_type"],
        "training_approach": item["training_approach"],
        "feature_count": item["feature_count"],
        "model_path": item["model_path"],
        "calibration_method": item["calibration_method"],
        "status": item["status"],
        "validation_average_precision": (
            (item["calibration_validation_metrics"] or {}).get("average_precision")
            or (item["validation_metrics"] or {}).get("average_precision")
        ),
        "validation_brier_score": (
            (item["calibration_validation_metrics"] or {}).get("brier_score")
            or (item["validation_metrics"] or {}).get("brier_score")
        ),
        "test_average_precision": (
            (item["calibration_test_metrics"] or {}).get("average_precision")
            or (item["test_metrics"] or {}).get("average_precision")
        ),
    }
    for item in registry
])
flat.to_csv(registry_csv, index=False)

# Select using the held-out calibration-selection part of validation.
# Test metrics are recorded above but never enter this ranking.
eligible = flat.dropna(
    subset=["validation_average_precision", "validation_brier_score"]
)
eligible = eligible.loc[
    eligible["status"] == "available"
].copy()
eligible = eligible.loc[
    eligible["experiment_id"].map(
        lambda name: name in methods and name in thresholds
    )
]
selection_path = REPORTS / "final_model_selection.json"
if eligible.empty:
    selection = {
        "status": "selection_blocked",
        "reason": "No model has complete validation-selection calibration evidence, threshold and model artifact.",
        "missing_evidence": [
            "calibration_selection_comparison.csv",
            "selected_calibration_methods.json",
            "threshold_configurations.json",
            "model file",
        ],
    }
else:
    eligible = eligible.sort_values(
        ["validation_average_precision", "validation_brier_score", "experiment_id"],
        ascending=[False, True, True],
    )
    winner = eligible.iloc[0]
    selection = {
        "status": "validation_selected",
        "model_id": winner["experiment_id"],
        "calibration_method": methods[winner["experiment_id"]],
        "threshold_strategy": "recall_with_20pct_workload_cap",
        "threshold": thresholds[winner["experiment_id"]]["recall_with_20pct_workload_cap"],
        "validation_average_precision": winner["validation_average_precision"],
        "validation_brier_score": winner["validation_brier_score"],
        "criterion": "Highest calibration-selection validation average precision; lower Brier breaks a tie.",
        "test_metrics_used_for_selection": False,
        "trade_off": "A 20% investigation workload cap bounds the recall-oriented decision rule.",
    }
selection_path.write_text(json.dumps(selection, indent=2, default=str), encoding="utf-8")
print("Registry:", registry_json, registry_csv)
print("Selection:", selection)
