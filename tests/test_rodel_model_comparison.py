"""Tests for Rodel's held-out model-comparison audit."""
import csv
import tempfile
import unittest
from pathlib import Path

from scripts.rodel_model_comparison import calculate_metrics, compare, read_and_validate


class RodelModelComparisonTests(unittest.TestCase):
    def create_csv(self, second_support=(10, 10), corrupt=False):
        first = {"Model": "Baseline", "TN": 8, "FP": 2, "FN": 3, "TP": 7}
        second = {"Model": "Selected C + validation threshold", "TN": second_support[0]-1,
                  "FP": 1, "FN": 2, "TP": second_support[1]-2}
        rows = []
        for row in (first, second):
            row.update(calculate_metrics(row["TN"], row["FP"], row["FN"], row["TP"]))
            rows.append(row)
        if corrupt:
            rows[1]["F1"] = 0.99
        tmp = tempfile.TemporaryDirectory()
        path = Path(tmp.name) / "results.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        self.addCleanup(tmp.cleanup)
        return path

    def test_known_confusion_matrix_metrics(self):
        metrics = calculate_metrics(80, 20, 10, 30)
        self.assertAlmostEqual(metrics["Precision"], 0.6)
        self.assertAlmostEqual(metrics["Recall"], 0.75)
        self.assertAlmostEqual(metrics["FPR"], 0.2)

    def test_comparison_is_in_percentage_points(self):
        rows = read_and_validate(self.create_csv())
        result = compare(rows)
        self.assertGreater(result["Recall"], 0)
        self.assertAlmostEqual(result["Recall"], 10)

    def test_rejects_different_class_support(self):
        with self.assertRaisesRegex(ValueError, "identical class supports"):
            read_and_validate(self.create_csv(second_support=(11, 10)))

    def test_rejects_falsified_metric(self):
        with self.assertRaisesRegex(ValueError, "Incorrect F1"):
            read_and_validate(self.create_csv(corrupt=True))

    def test_handles_zero_denominators_without_crash(self):
        metrics = calculate_metrics(0, 0, 0, 0)
        self.assertTrue(metrics["Recall"] != metrics["Recall"])  # NaN


if __name__ == "__main__":
    unittest.main()
