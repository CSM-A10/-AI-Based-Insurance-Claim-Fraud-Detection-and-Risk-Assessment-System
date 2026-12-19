"""Validate raw claims against a trusted, fitted model package before inference."""

import importlib.util
import json
import math
from numbers import Real
from pathlib import Path

import joblib


class InputValidationError(ValueError):
    pass


class ValidatedFraudInference:
    """Keep each package's fitted preprocessing and inference implementation intact."""

    def __init__(self, package_dir):
        self.package_dir = Path(package_dir).resolve()
        self.metadata = json.loads((self.package_dir / "package_metadata.json").read_text())
        self.fields = tuple(self.metadata["raw_input_columns"])
        if len(self.fields) != 29 or len(set(self.fields)) != 29:
            raise ValueError("Unexpected raw input schema")

        preprocessor = joblib.load(self.package_dir / "preprocessor.joblib")
        transformer = preprocessor.named_transformers_["categorical"]
        encoder = transformer.named_steps["encoder"]
        columns = list(preprocessor.transformers_[1][2])
        if len(columns) != len(encoder.categories_):
            raise ValueError("Categorical encoder schema mismatch")
        self.categories = {
            name: frozenset(values.tolist())
            for name, values in zip(columns, encoder.categories_)
            if name in self.fields
        }
        if set(self.categories) != set(self.metadata["categorical_columns"]):
            raise ValueError("Package categorical schema mismatch")

        spec = importlib.util.spec_from_file_location(
            f"fraud_inference_{self.metadata['model_id']}",
            self.package_dir / "inference_pipeline.py",
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.inference = module.FraudInference(self.package_dir)

    def validate(self, record):
        if not isinstance(record, dict):
            raise InputValidationError("Input must be a record object")
        missing = sorted(set(self.fields) - set(record))
        extra = sorted(set(record) - set(self.fields))
        if missing or extra:
            raise InputValidationError(f"Missing fields: {missing}. Unexpected fields: {extra}")
        for name in self.metadata["numeric_columns"]:
            value = record[name]
            if value is None:
                continue  # The fitted numeric imputer handles null.
            if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
                raise InputValidationError(f"{name} must be a finite number or null")
        for name, allowed in self.categories.items():
            value = record[name]
            if value is None:
                continue  # The fitted categorical imputer handles null.
            if not isinstance(value, str) or value not in allowed:
                raise InputValidationError(f"{name} must be a fitted category or null")
        return {name: record[name] for name in self.fields}

    def predict(self, record):
        return self.inference.predict(self.validate(record))
