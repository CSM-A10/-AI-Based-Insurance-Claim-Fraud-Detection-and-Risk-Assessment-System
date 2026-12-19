
from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib

class FraudInference:
    def __init__(self, package_dir):
        self.package_dir = Path(package_dir)
        self.meta = json.loads(
            (self.package_dir / "package_metadata.json").read_text(
                encoding="utf-8"
            )
        )
        self.preprocessor = joblib.load(
            self.package_dir / "preprocessor.joblib"
        )
        model_path = (
            self.package_dir
            / self.meta["model_filename"]
        )
        if self.meta["model_format"] == "keras":
            import tensorflow as tf
            self.model = tf.keras.models.load_model(model_path)
        else:
            self.model = joblib.load(model_path)

        self.method = self.meta["calibration_method"]
        if self.method in {"platt", "isotonic"}:
            self.calibrators = joblib.load(
                self.package_dir / "calibrators.joblib"
            )
            if self.method not in self.calibrators:
                raise ValueError(
                    "Selected calibrator is missing."
                )
        else:
            self.calibrators = None

        actual_names = (
            self.preprocessor
            .get_feature_names_out()
            .tolist()
        )
        if actual_names != self.meta["feature_names"]:
            raise ValueError(
                "Preprocessing feature order differs "
                "from package metadata."
            )

    def _prepare(self, records):
        frame = pd.DataFrame(
            [records] if isinstance(records, dict)
            else records
        ).copy()

        required = self.meta["raw_input_columns"]
        missing = sorted(
            set(required) - set(frame.columns)
        )
        if missing:
            raise ValueError(
                f"Missing required input columns: {missing}"
            )
        frame = frame[required].copy()

        for col in self.meta["numeric_columns"]:
            frame[col] = pd.to_numeric(
                frame[col], errors="coerce"
            )
            if np.isinf(
                frame[col].to_numpy(dtype=float)
            ).any():
                raise ValueError(
                    f"Infinite numeric input: {col}"
                )

        for col in self.meta["categorical_columns"]:
            if col in frame.columns:
                frame[col] = (
                    frame[col].astype("string")
                    .astype(object)
                )
                frame[col] = frame[col].where(
                    pd.notna(frame[col]), np.nan
                )

        expected = list(
            self.preprocessor.feature_names_in_
        )
        if (
            "ClaimReportedSameNamedMonth"
            in expected
        ):
            accident = (
                frame["Month"]
                .astype("string")
                .str.strip()
                .str.casefold()
            )
            claimed = (
                frame["MonthClaimed"]
                .astype("string")
                .str.strip()
                .str.casefold()
            )
            same = accident.eq(claimed)
            derived = (
                same.map({
                    True: "Yes",
                    False: "No",
                })
                .astype("string")
                .astype(object)
            )
            frame[
                "ClaimReportedSameNamedMonth"
            ] = derived.where(
                accident.notna()
                & claimed.notna(),
                np.nan,
            )

        if set(frame.columns) != set(expected):
            raise ValueError(
                "Prepared fields do not match the "
                "trained preprocessing schema."
            )
        return frame[expected]

    def predict(self, records):
        prepared = self._prepare(records)
        encoded = np.asarray(
            self.preprocessor.transform(
                prepared
            ),
            dtype=np.float32,
        )
        if encoded.shape[1] != len(
            self.meta["feature_names"]
        ):
            raise ValueError(
                "Transformed feature count differs."
            )
        if not np.isfinite(encoded).all():
            raise ValueError(
                "Nonfinite transformed features."
            )

        if self.meta["model_format"] == "keras":
            raw = self.model.predict(
                encoded,
                batch_size=1024,
                verbose=0,
            ).reshape(-1)
        else:
            raw = self.model.predict_proba(
                encoded
            )[:, 1]

        raw = np.asarray(raw, dtype=float)
        if not np.isfinite(raw).all():
            raise ValueError(
                "Invalid model probabilities."
            )

        calibrated = None
        if self.method == "platt":
            bounded = np.clip(
                raw, 1e-7, 1 - 1e-7
            )
            logits = np.log(
                bounded / (1 - bounded)
            ).reshape(-1, 1)
            calibrated = (
                self.calibrators["platt"]
                .predict_proba(logits)[:, 1]
            )
        elif self.method == "isotonic":
            calibrated = (
                self.calibrators["isotonic"]
                .predict(raw)
            )

        decision_probability = (
            np.asarray(
                calibrated, dtype=float
            )
            if calibrated is not None
            else raw
        )
        if (
            not np.isfinite(
                decision_probability
            ).all()
            or (
                (decision_probability < 0)
                | (decision_probability > 1)
            ).any()
        ):
            raise ValueError(
                "Decision probabilities outside [0, 1]."
            )

        score = (
            100 * decision_probability
        )
        categories = np.select(
            [
                score < 30,
                score < 60,
                score < 80,
            ],
            [
                "Low",
                "Medium",
                "High",
            ],
            default="Critical",
        )
        threshold = float(
            self.meta["threshold"]
        )

        return pd.DataFrame({
            "fraud_probability": raw,
            "calibrated_probability": (
                calibrated
                if calibrated is not None
                else [np.nan] * len(raw)
            ),
            "probability_for_decision": (
                decision_probability
            ),
            "risk_score": score,
            "risk_category": categories,
            "selected_decision_threshold": (
                threshold
            ),
            "model_identifier": (
                self.meta["model_id"]
            ),
            "investigation_priority": (
                np.where(
                    decision_probability
                    >= threshold,
                    "Review",
                    "Routine",
                )
            ),
            "calibration_method": (
                self.method
            ),
        })
