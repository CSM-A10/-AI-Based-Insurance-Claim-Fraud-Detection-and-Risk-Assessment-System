"""Run with PHASE2_PACKAGE_ROOT pointing at extracted, trusted model packages."""

import os
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from phase2_input_validation import InputValidationError, ValidatedFraudInference


PACKAGE_ROOT = Path(os.environ["PHASE2_PACKAGE_ROOT"])


class PackageChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packages = {}
        for name in ("Overall_Selected_Model", "Research_Cost_Sensitive_ANN"):
            cls.packages[name] = ValidatedFraudInference(PACKAGE_ROOT / name)

    def test_xgboost(self):
        self.check_package("Overall_Selected_Model")

    def test_ann(self):
        self.check_package("Research_Cost_Sensitive_ANN")

    def check_package(self, package_name):
        package = self.packages[package_name]
        record = {
            field: (1.0 if field in package.metadata["numeric_columns"] else next(iter(sorted(package.categories[field]))))
            for field in package.fields
        }
        self.assertNotIn("ClaimReportedSameNamedMonth", record)
        package.validate(record)
        output = package.predict(record).iloc[0]
        p = output.probability_for_decision
        self.assertGreaterEqual(p, 0)
        self.assertLessEqual(p, 1)
        self.assertAlmostEqual(output.risk_score, 100 * p)
        self.assertEqual(output.selected_decision_threshold, package.metadata["threshold"])
        self.assertEqual(output.model_identifier, package.metadata["model_id"])
        category = "Low" if output.risk_score < 30 else "Medium" if output.risk_score < 60 else "High" if output.risk_score < 80 else "Critical"
        self.assertEqual(output.risk_category, category)
        self.assertEqual(output.investigation_priority, "Review" if p >= package.metadata["threshold"] else "Routine")
        self.assertEqual(output.calibration_method, package.metadata["calibration_method"])
        for field, value in (("Age", "bad"), ("Deductible", "bad"), ("Month", "not-a-month"), ("Make", "not-a-make"), ("Age", float("inf")), ("Age", float("nan")), ("Deductible", -float("inf"))):
            invalid = dict(record, **{field: value})
            with self.subTest(package=package_name, field=field, value=value):
                with self.assertRaises(InputValidationError):
                    package.predict(invalid)
        for invalid in ({k: v for k, v in record.items() if k != "Age"}, dict(record, Extra="value")):
            with self.assertRaises(InputValidationError):
                package.predict(invalid)
        null_record = dict(record, Age=None, Month=None)
        self.assertTrue(np.isfinite(package.predict(null_record).iloc[0].probability_for_decision))


if __name__ == "__main__":
    unittest.main()
