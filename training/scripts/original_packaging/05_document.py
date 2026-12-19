from pathlib import Path
import hashlib
import json
import platform
import pandas as pd

ROOT = Path("/content/drive/MyDrive/Insurance_Fraud_Detection")
DOCS = ROOT / "09_Research_Documentation"
REPORTS = ROOT / "07_Results_Reports"
PACKAGE = ROOT / "08_Final_Model_Package"
DATASET = ROOT / "01_Dataset/fraud_oracle.csv"
QUESTION = (
    "How do synthetic oversampling and cost-sensitive learning affect "
    "the performance, calibration and explainability of ANN-based "
    "automobile insurance fraud detection, compared with conventional "
    "machine-learning models?"
)

def load_json(path, fallback=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else fallback

def load_csv(path):
    return pd.read_csv(path) if path.is_file() else pd.DataFrame()

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

registry = load_json(REPORTS / "final_experiment_registry.json", [])
selection = load_json(REPORTS / "final_model_selection.json", {})
validation = load_json(REPORTS / "final_package_validation_report.json", {})
package = load_json(PACKAGE / "package_metadata.json", {})
inventory = load_json(
    REPORTS / "final_packaging_artifact_inventory.json", {}
)
final_comparison = load_csv(
    REPORTS / "06_Final_Evaluation/selected_method_seven_model_comparison.csv"
)
shap_top = load_csv(
    REPORTS / "06_Final_Evaluation/top_shap_features.csv"
)
audit = load_json(
    REPORTS / "01_Dataset_Audit_EDA/notebook_completion_report.json", {}
)
preprocessing = load_json(
    REPORTS / "02_Preprocessing/notebook_02_completion_report.json", {}
)
calibration = load_json(
    REPORTS / "05_Calibration_Risk/notebook_05_completion_report.json", {}
)

dataset_frame = pd.read_csv(DATASET, low_memory=False)
if "FraudFound_P" not in dataset_frame:
    raise KeyError("Dataset target is missing.")
counts = dataset_frame["FraudFound_P"].value_counts().to_dict()
dataset_summary = {
    "rows": int(len(dataset_frame)),
    "columns": int(dataset_frame.shape[1]),
    "target_counts": {str(k): int(v) for k, v in counts.items()},
    "sha256": sha256(DATASET),
    "historical_period": (
        "Approximately 1994–1996 per project context; "
        "verify against original dataset provenance."
    ),
}

reproducibility = {
    "python": platform.python_version(),
    "dataset": dataset_summary,
    "selection": selection,
    "package_version": package.get("package_version"),
    "seed": package.get("random_seed"),
    "split_source_hash": package.get("split_source_sha256"),
    "artifact_inventory": str(
        REPORTS / "final_packaging_artifact_inventory.json"
    ),
    "bitwise_reproducibility": (
        "Not guaranteed across hardware or software versions."
    ),
    "package_files_sha256": {
        p.name: sha256(p) for p in PACKAGE.iterdir() if p.is_file()
    },
}
(DOCS / "reproducibility_manifest.json").write_text(
    json.dumps(reproducibility, indent=2, default=str),
    encoding="utf-8"
)
(DOCS / "dataset_card.json").write_text(
    json.dumps({
        "name": "Automobile insurance fraud dataset",
        "canonical_file": str(DATASET),
        **dataset_summary,
        "target": "FraudFound_P: 0 genuine, 1 reported fraud",
        "identifier_exclusion": "PolicyNumber",
        "limitation": (
            "Historical claims may not represent current insurance "
            "practice or fraud patterns."
        ),
    }, indent=2), encoding="utf-8"
)
(DOCS / "model_card.json").write_text(
    json.dumps({
        "project": "AI-Based Insurance Claim Fraud Detection and Risk Assessment System",
        "selected_model": selection.get("model_id"),
        "selection_status": selection.get("status"),
        "selection_criterion": selection.get("criterion"),
        "intended_use": "Human investigation prioritization.",
        "out_of_scope": "Automatic claim denial or proof of fraud.",
        "risk_score": "Calibrated fraud probability × 100",
        "calibration_method": package.get("calibration_method"),
        "package_validation": validation.get("status", "unavailable"),
        "known_risks": [
            "Historical distribution shift",
            "Possible prediction-time ambiguity in retained fields",
            "Calibration drift",
            "False positives and missed fraud",
        ],
    }, indent=2, default=str), encoding="utf-8"
)

def table_or_pending(frame):
    return frame.to_markdown(index=False) if not frame.empty else "Pending: saved results unavailable."

sections = [
    ("Abstract",
     "This report consolidates available results from seven fraud-classification "
     "experiments. Quantitative conclusions below are included only where saved "
     "execution artifacts are available."),
    ("Introduction",
     "The system estimates fraud risk to prioritize human claim review."),
    ("Problem statement",
     "Fraud is a minority outcome. Useful evaluation must consider missed fraud, "
     "false alarms, probability reliability and investigation capacity."),
    ("Research question", QUESTION),
    ("Research objectives",
     "Compare conventional ML, ANN oversampling and cost-sensitive training; "
     "evaluate calibration, operational prioritization and explanations."),
    ("Dataset description", json.dumps(dataset_summary, indent=2)),
    ("Exploratory data analysis summary",
     json.dumps({
         "status": audit.get("status", "unavailable"),
         "shape": audit.get("actual_shape"),
         "duplicate_rows": audit.get("exact_duplicate_rows_after_first"),
     }, indent=2)),
    ("Data preprocessing methodology",
     json.dumps({
         "status": preprocessing.get("status", "unavailable"),
         "split_report": preprocessing.get("split_report"),
         "configuration": preprocessing.get("preprocessing_configuration"),
     }, indent=2, default=str)),
    ("Feature engineering",
     json.dumps(preprocessing.get("engineered_features", "Pending: report unavailable"),
                indent=2, default=str)),
    ("Class imbalance problem",
     f"Observed target counts in the canonical CSV: {counts}. "
     "Accuracy alone is insufficient for minority fraud detection."),
    ("Traditional machine-learning methodology",
     "Logistic Regression, Random Forest, standard XGBoost and class-weighted "
     "XGBoost used the saved Notebook 02 split."),
    ("ANN methodology",
     "Baseline, SMOTENC and weighted-loss ANN experiments used the same "
     "saved feature schema and validation data."),
    ("SMOTENC methodology",
     "Synthetic oversampling was restricted to training data and treated "
     "categorical variables separately from numeric measurements."),
    ("Cost-sensitive learning methodology",
     "Weighted binary cross-entropy penalized minority-class errors using "
     "training-derived class weights."),
    ("Model evaluation methodology",
     "Validation controlled model and threshold selection. Held-out test "
     "results were reserved for reporting. Metrics include average precision, "
     "ROC-AUC, recall, precision, MCC, Brier score and workload."),
    ("Calibration methodology",
     json.dumps({
         "methods": "Platt scaling and isotonic regression",
         "selection": calibration.get("selected_calibration_methods", "unavailable"),
     }, indent=2, default=str)),
    ("Risk assessment methodology",
     "RiskScore = calibrated fraud probability × 100. Proposed categories "
     "are operational aids, not validated fraud boundaries."),
    ("SHAP explainability methodology",
     "Available SHAP artifacts describe model behavior, not causation. "
     "Top-feature table:\n\n" + table_or_pending(shap_top.head(30))),
    ("Experimental results", table_or_pending(final_comparison)),
    ("Comparative analysis",
     "Interpret the table above across fraud capture, false positives, "
     "calibration and workload. Any unavailable metric remains pending."),
    ("Final model selection rationale",
     json.dumps(selection, indent=2, default=str)),
    ("Operational implications",
     "Predictions should guide human investigation. Monitoring, data-quality "
     "checks and calibration review are required before operational use."),
    ("Limitations",
     "The historical 1994–1996 period limits modern generalization. "
     "Synthetic samples are not new fraud evidence. SHAP is non-causal. "
     "External modern validation is still needed."),
    ("Ethical considerations",
     "Review false-positive burdens and potential disparate effects. "
     "Do not automatically reject claims using risk scores."),
    ("Conclusion",
     "The selected model and observed results are recorded above when "
     "available. Package readiness depends on the executed validation report."),
    ("Future work",
     "Validate on modern claims, monitor drift and calibration, and study "
     "investigator workload and group fairness."),
    ("References",
     "Pending: add only sources actually consulted and verified for the final submission."),
]
report_lines = [
    "# AI-Based Insurance Claim Fraud Detection and Risk Assessment System",
    "", "Research report generated from saved project artifacts.", ""
]
for title, body in sections:
    report_lines.extend([f"## {title}", "", str(body), ""])
(DOCS / "academic_research_report.md").write_text(
    "\n".join(report_lines), encoding="utf-8"
)

summary = {
    "experiments_registered": len(registry),
    "experiment_ids": [x["experiment_id"] for x in registry],
    "final_model": selection.get("model_id"),
    "selection_status": selection.get("status"),
    "selection_rationale": selection.get("criterion"),
    "validation_performance": {
        "average_precision": selection.get("validation_average_precision"),
        "brier_score": selection.get("validation_brier_score"),
    },
    "independent_test_performance": next(
        (
            item.get("test_metrics") for item in registry
            if item["experiment_id"] == selection.get("model_id")
        ), None
    ),
    "calibration_method": package.get("calibration_method"),
    "risk_scoring": "Calibrated fraud probability × 100",
    "explainability": "SHAP artifacts where available",
    "inference_module": str(PACKAGE / "inference_pipeline.py"),
    "package_validation": validation.get("status", "unavailable"),
    "application_readiness": (
        "Research package validated; full-stack application not built."
        if validation.get("status") == "PASSED"
        else "Package validation pending or failed; full-stack application not built."
    ),
    "limitations": [
        "Historical dataset and potential distribution shift",
        "Prediction-time availability requires operational review",
        "External modern validation remains necessary",
    ],
}
(DOCS / "final_project_summary.json").write_text(
    json.dumps(summary, indent=2, default=str), encoding="utf-8"
)
print("Research documentation:", DOCS)
print("Selection:", summary["selection_status"])
print("Package validation:", summary["package_validation"])
