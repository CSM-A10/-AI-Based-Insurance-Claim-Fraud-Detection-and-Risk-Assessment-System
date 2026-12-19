from pathlib import Path
import hashlib
import json
import shutil
import sys
import pandas as pd

ROOT = Path("/content/drive/MyDrive/Insurance_Fraud_Detection")
PREP = ROOT / "03_Preprocessing"
CAL = ROOT / "05_Calibration_Risk"
PACKAGE = ROOT / "08_Final_Model_Package"
REPORTS = ROOT / "07_Results_Reports"
SCRIPTS = ROOT / "10_Final_Packaging_Scripts"

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

selection_path = REPORTS / "final_model_selection.json"
if not selection_path.is_file():
    raise FileNotFoundError(f"Selection missing: {selection_path}")
selection = json.loads(selection_path.read_text(encoding="utf-8"))
if selection.get("status") != "validation_selected":
    print("Package blocked:", selection.get("reason", "No valid selection"))
    sys.exit(0)

model_id = selection["model_id"]
model_path = (
    ROOT / "04_Models/ANN" / f"{model_id}.keras"
    if model_id.startswith("ann_")
    else ROOT / "04_Models/Traditional_ML" / f"{model_id}.joblib"
)
calibrator_path = CAL / f"{model_id}_calibrators.joblib"
preprocessor_path = PREP / "preprocessor.joblib"
names_path = PREP / "model_feature_names.json"
groups_path = PREP / "feature_groups.json"
split_path = PREP / "split_metadata.json"
inference_path = SCRIPTS / "inference_pipeline.py"
sources = [
    model_path, preprocessor_path, names_path,
    groups_path, split_path, inference_path
]
if selection["calibration_method"] != "original":
    sources.append(calibrator_path)
missing = [str(p) for p in sources if not p.is_file()]
if missing:
    raise FileNotFoundError(f"Package inputs missing: {missing}")

feature_names = json.loads(names_path.read_text(encoding="utf-8"))
groups = json.loads(groups_path.read_text(encoding="utf-8"))
split = json.loads(split_path.read_text(encoding="utf-8"))
if not isinstance(feature_names, list) or not feature_names:
    raise ValueError("Feature-name artifact is invalid.")
if any("FraudFound_P" in name or "PolicyNumber" in name
       for name in feature_names):
    raise ValueError("Target or identifier appears in model feature order.")

# The raw interface excludes the row-wise engineered field; the module
# recreates it before invoking the fitted preprocessor.
engineered = {"ClaimReportedSameNamedMonth"}
raw_inputs = [
    col for col in groups["numeric_columns"] + groups["categorical_columns"]
    if col not in engineered
]
if len(raw_inputs) != len(set(raw_inputs)):
    raise ValueError("Duplicate raw input names.")
if "FraudFound_P" in raw_inputs or "PolicyNumber" in raw_inputs:
    raise ValueError("Target or identifier appears in the raw interface.")

for source in sources:
    destination = PACKAGE / source.name
    if destination.exists():
        if sha256(destination) != sha256(source):
            raise FileExistsError(
                f"Package file exists with different contents: {destination}"
            )
    else:
        shutil.copy2(source, destination)

metadata = {
    "package_version": "1.0.0",
    "model_id": model_id,
    "model_filename": model_path.name,
    "model_format": "keras" if model_id.startswith("ann_") else "joblib",
    "calibration_method": selection["calibration_method"],
    "threshold_strategy": selection["threshold_strategy"],
    "threshold": selection["threshold"],
    "risk_score_formula": "calibrated fraud probability × 100",
    "raw_input_columns": raw_inputs,
    "numeric_columns": groups["numeric_columns"],
    "categorical_columns": groups["categorical_columns"],
    "feature_names": feature_names,
    "dataset_path": str(ROOT / "01_Dataset/fraud_oracle.csv"),
    "dataset_sha256": sha256(ROOT / "01_Dataset/fraud_oracle.csv"),
    "split_source_sha256": split.get("source_hash"),
    "random_seed": 42,
    "selection_evidence": selection,
    "proposed_risk_categories": {
        "Low": "[0,30)", "Medium": "[30,60)",
        "High": "[60,80)", "Critical": "[80,100]"
    },
    "intended_use": "Prioritize claims for human investigation.",
    "out_of_scope": "Automatic claim rejection or proof of fraud.",
}
metadata_path = PACKAGE / "package_metadata.json"
if metadata_path.exists():
    old = json.loads(metadata_path.read_text(encoding="utf-8"))
    if old != metadata:
        raise FileExistsError(
            "Package metadata exists with different contents. "
            "Review the existing package before replacing it."
        )
else:
    metadata_path.write_text(
        json.dumps(metadata, indent=2, default=str), encoding="utf-8"
    )

hashes = {
    p.name: sha256(p) for p in PACKAGE.iterdir()
    if p.is_file() and p.name != "file_hashes.json"
}
(PACKAGE / "file_hashes.json").write_text(
    json.dumps(hashes, indent=2), encoding="utf-8"
)
(PACKAGE / "INFERENCE_INSTRUCTIONS.txt").write_text(
    "Install dependencies from dependencies.txt. Import FraudInference "
    "from inference_pipeline.py, construct it with this package directory, "
    "then call predict(record_dict_or_dataframe). Supply the raw input "
    "columns listed in package_metadata.json. Risk scores prioritize "
    "human review; they do not prove fraud.\n",
    encoding="utf-8"
)
(PACKAGE / "dependencies.txt").write_text(
    "numpy\npandas\nscikit-learn\njoblib\n"
    + ("tensorflow\n" if model_id.startswith("ann_") else "")
    + ("xgboost\n" if model_id.startswith("xgboost") else ""),
    encoding="utf-8"
)
print("Built package:", PACKAGE)
print("Selected model:", model_id)
