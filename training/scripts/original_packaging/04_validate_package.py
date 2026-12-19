from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path("/content/drive/MyDrive/Insurance_Fraud_Detection")
PACKAGE = ROOT / "08_Final_Model_Package"
REPORTS = ROOT / "07_Results_Reports"
sys.path.insert(0, str(PACKAGE))
from inference_pipeline import FraudInference

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

metadata_path = PACKAGE / "package_metadata.json"
if not metadata_path.is_file():
    print("Validation blocked: package metadata is missing.")
    sys.exit(0)

meta = json.loads(metadata_path.read_text(encoding="utf-8"))
hashes = json.loads(
    (PACKAGE / "file_hashes.json").read_text(encoding="utf-8")
)
checks = {
    "package_file_hashes_match": all(
        (PACKAGE / name).is_file()
        and sha256(PACKAGE / name) == digest
        for name, digest in hashes.items()
    ),
    "dataset_hash_matches": (
        sha256(ROOT / "01_Dataset/fraud_oracle.csv")
        == meta["dataset_sha256"]
    ),
}
pipeline = FraudInference(PACKAGE)
checks["model_loaded"] = pipeline.model is not None
checks["preprocessor_loaded"] = pipeline.preprocessor is not None
checks["calibrator_loaded_if_selected"] = (
    pipeline.method == "original" or pipeline.calibrator is not None
)
checks["feature_order_matches"] = (
    pipeline.preprocessor.get_feature_names_out().tolist()
    == meta["feature_names"]
)

# Create values from the trained preprocessing schema, then label them
# explicitly as synthetic. This is a software test, not a real claim.
synthetic = {}
for col in meta["raw_input_columns"]:
    if col in meta["numeric_columns"]:
        synthetic[col] = 0.0
    else:
        synthetic[col] = "Unknown"
for col in ["Month", "MonthClaimed"]:
    if col in synthetic:
        synthetic[col] = "Jan"
prediction = pipeline.predict(synthetic)
checks["synthetic_prediction_returned"] = len(prediction) == 1
checks["probabilities_valid"] = bool(
    prediction["fraud_probability"].between(0, 1).all()
    and prediction["probability_for_decision"].between(0, 1).all()
)
checks["risk_score_valid"] = bool(
    prediction["risk_score"].between(0, 100).all()
)
checks["risk_category_valid"] = bool(
    prediction["risk_category"].isin(
        ["Low", "Medium", "High", "Critical"]
    ).all()
)
checks["threshold_matches"] = bool(
    np.isclose(
        prediction.iloc[0]["selected_decision_threshold"],
        meta["threshold"]
    )
)
try:
    pipeline.predict({
        key: value for key, value in synthetic.items()
        if key != meta["raw_input_columns"][0]
    })
    checks["missing_column_rejected"] = False
except ValueError as exc:
    checks["missing_column_rejected"] = (
        "Missing required input columns" in str(exc)
    )
with_extra = {
    **synthetic,
    "PolicyNumber": 123,
    "FraudFound_P": 1,
    "unused_field": "ignored",
}
extra_prediction = pipeline.predict(with_extra)
checks["extra_columns_ignored"] = bool(
    np.allclose(
        prediction["fraud_probability"],
        extra_prediction["fraud_probability"]
    )
)
checks["target_identifier_excluded"] = (
    "FraudFound_P" not in meta["raw_input_columns"]
    and "PolicyNumber" not in meta["raw_input_columns"]
)
report = {
    "status": "PASSED" if all(checks.values()) else "FAILED",
    "checks": checks,
    "synthetic_example_only": synthetic,
    "synthetic_output_only": prediction.to_dict(orient="records")[0],
    "interpretation": (
        "The synthetic output tests software behaviour. It is not a "
        "research result or a prediction for an actual claim."
    ),
}
output = REPORTS / "final_package_validation_report.json"
output.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
print("Package validation:", report["status"])
print("Report:", output)
if report["status"] != "PASSED":
    raise RuntimeError(f"Package validation failed: {checks}")
