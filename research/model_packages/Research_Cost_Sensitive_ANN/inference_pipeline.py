from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib

class FraudInference:
    """Inference from one trusted package built by this project."""

    def __init__(self, package_dir):
        self.package_dir = Path(package_dir).resolve()
        metadata_path = self.package_dir / "package_metadata.json"
        if not metadata_path.is_file():
            raise FileNotFoundError(metadata_path)
        self.meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.model_id = self.meta["model_id"]
        self.method = self.meta["calibration_method"]
        self.threshold = float(self.meta["threshold"])
        self.input_columns = list(self.meta["raw_input_columns"])
        self.numeric_columns = list(self.meta["numeric_columns"])
        self.categorical_columns = list(self.meta["categorical_columns"])
        self.feature_names = list(self.meta["feature_names"])
        if "FraudFound_P" in self.input_columns or "PolicyNumber" in self.input_columns:
            raise ValueError("Target or policy identifier in package input schema.")
        if not 0 <= self.threshold <= 1:
            raise ValueError("Invalid package threshold.")

        # Load only files copied from the verified project's own artifacts.
        self.preprocessor = joblib.load(self.package_dir / "preprocessor.joblib")
        model_path = self.package_dir / self.meta["model_filename"]
        if self.meta["model_format"] == "keras":
            import tensorflow as tf
            self.model = tf.keras.models.load_model(model_path)
        elif self.meta["model_format"] == "joblib":
            self.model = joblib.load(model_path)
        else:
            raise ValueError("Unsupported model format.")
        if self.method in {"platt", "isotonic"}:
            objects = joblib.load(self.package_dir / "calibrators.joblib")
            if self.method not in objects:
                raise ValueError("Selected calibrator is absent.")
            self.calibrator = objects[self.method]
        elif self.method == "original":
            self.calibrator = None
        else:
            raise ValueError("Unsupported calibration method.")

        actual_names = self.preprocessor.get_feature_names_out().tolist()
        if actual_names != self.feature_names:
            raise ValueError("Preprocessor output feature order differs from package.")

    def _prepare(self, records):
        if isinstance(records, dict):
            frame = pd.DataFrame([records])
        else:
            frame = pd.DataFrame(records).copy()
        missing = sorted(set(self.input_columns) - set(frame.columns))
        if missing:
            raise ValueError(f"Missing required input columns: {missing}")
        # Ignore extra fields, including a supplied target or identifier.
        frame = frame[self.input_columns].copy()
        for col in self.numeric_columns:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
            if np.isinf(frame[col].to_numpy(dtype=float)).any():
                raise ValueError(f"Infinite value in {col}")
        for col in self.categorical_columns:
            if col in frame:
                frame[col] = frame[col].astype("string").astype(object)
                frame[col] = frame[col].where(pd.notna(frame[col]), np.nan)

        # Reproduce Notebook 02's row-wise engineered feature.
        if "ClaimReportedSameNamedMonth" in self.preprocessor.feature_names_in_:
            accident = frame["Month"].astype("string").str.strip().str.casefold()
            claimed = frame["MonthClaimed"].astype("string").str.strip().str.casefold()
            same = accident.eq(claimed)
            same = same.where(accident.notna() & claimed.notna(), pd.NA)
            frame["ClaimReportedSameNamedMonth"] = (
                same.map({True: "Yes", False: "No"})
                .astype("string").astype(object)
            )
            frame["ClaimReportedSameNamedMonth"] = frame[
                "ClaimReportedSameNamedMonth"
            ].where(pd.notna(frame["ClaimReportedSameNamedMonth"]), np.nan)
        expected = list(self.preprocessor.feature_names_in_)
        if set(frame.columns) != set(expected):
            raise ValueError(
                "Prepared input schema differs from the trained preprocessor."
            )
        return frame[expected]

    def predict(self, records):
        prepared = self._prepare(records)
        transformed = np.asarray(
            self.preprocessor.transform(prepared), dtype=np.float32
        )
        if transformed.shape[1] != len(self.feature_names):
            raise ValueError("Transformed feature count differs from model schema.")
        if not np.isfinite(transformed).all():
            raise ValueError("Nonfinite transformed values.")
        if self.meta["model_format"] == "keras":
            raw = self.model.predict(
                transformed, batch_size=1024, verbose=0
            ).reshape(-1)
        else:
            raw = self.model.predict_proba(transformed)[:, 1]
        raw = np.asarray(raw, dtype=float)
        if not np.isfinite(raw).all() or ((raw < 0) | (raw > 1)).any():
            raise ValueError("Invalid model probabilities.")

        calibrated = None
        if self.method == "platt":
            clipped = np.clip(raw, 1e-7, 1 - 1e-7)
            logits = np.log(clipped / (1 - clipped)).reshape(-1, 1)
            calibrated = self.calibrator.predict_proba(logits)[:, 1]
        elif self.method == "isotonic":
            calibrated = self.calibrator.predict(raw)
        decision_p = np.asarray(
            calibrated if calibrated is not None else raw, dtype=float
        )
        if not np.isfinite(decision_p).all() or (
            (decision_p < 0) | (decision_p > 1)
        ).any():
            raise ValueError("Invalid calibrated probabilities.")
        scores = 100 * decision_p

        def category(score):
            if score < 30: return "Low"
            if score < 60: return "Medium"
            if score < 80: return "High"
            return "Critical"

        return pd.DataFrame({
            "fraud_probability": raw,
            "calibrated_probability": (
                calibrated if calibrated is not None
                else [np.nan] * len(raw)
            ),
            "probability_for_decision": decision_p,
            "risk_score": scores,
            "risk_category": [category(s) for s in scores],
            "selected_decision_threshold": self.threshold,
            "model_identifier": self.model_id,
            "investigation_priority": np.where(
                decision_p >= self.threshold, "Review", "Routine"
            ),
            "calibration_method": self.method,
        })
