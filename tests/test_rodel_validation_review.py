"""Validation-only hyperparameter selection regression tests."""
import csv
import tempfile
import unittest
from pathlib import Path

from scripts.rodel_validation_review import load_tuning, select_best, validate_selection


def row(c, f1):
    return {"C": str(c), "Accuracy": "0.8", "Precision": "0.7", "Recall": "0.6",
            "F1": str(f1), "FPR": "0.2", "FNR": "0.4", "Training seconds": "1.5"}


class RodelValidationReviewTests(unittest.TestCase):
    def csv_for(self, rows):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "validation.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_selects_highest_validation_f1(self):
        rows = [row(0.1, 0.70), row(1, 0.81), row(3, 0.79)]
        self.assertEqual(select_best(rows)["C"], "1")

    def test_ties_prefer_smaller_c(self):
        rows = [row(3, 0.88), row(1, 0.88)]
        self.assertEqual(select_best(rows)["C"], "1")

    def test_saved_config_matches_selection(self):
        rows = load_tuning(self.csv_for([row(1, 0.84), row(3, 0.85)]))
        self.assertEqual(validate_selection(rows, {"C": 3, "threshold": .5})["C"], "3")

    def test_rejects_mismatch_to_saved_config(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_selection([row(1, 0.9), row(3, 0.8)], {"C": 3, "threshold": .5})

    def test_rejects_duplicate_candidates(self):
        with self.assertRaisesRegex(ValueError, "repeated C"):
            load_tuning(self.csv_for([row(1, .75), row(1, .8)]))

    def test_rejects_invalid_threshold(self):
        with self.assertRaisesRegex(ValueError, "threshold"):
            validate_selection([row(1, .88)], {"C": 1, "threshold": 1.1})


if __name__ == "__main__":
    unittest.main()
