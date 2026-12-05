"""Subgroup audit tests prevent unsupported class-specific claims."""
import csv
import tempfile
import unittest
from pathlib import Path

from scripts.rodel_subgroup_coverage import (
    read_subgroups, totals, coverage_warnings, compare_to_final
)


class RodelSubgroupTests(unittest.TestCase):
    def make_csv(self, rows, fields):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "input.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def subgroup(self, **changes):
        value = {"URL subgroup": "deep links", "Rows": "4", "Benign": "0",
                 "Phishing": "4", "TN": "0", "FP": "0", "FN": "1", "TP": "3", "FPR": ""}
        value.update(changes)
        return value

    def test_warns_when_benign_class_missing(self):
        self.assertIn("no benign examples", coverage_warnings([self.subgroup()])[0])

    def test_refuses_fpr_without_benign_support(self):
        candidate = self.subgroup(FPR="0.0")
        with self.assertRaisesRegex(ValueError, "Undefined FPR"):
            read_subgroups(self.make_csv([candidate], list(candidate)))

    def test_rejects_class_support_mismatch(self):
        candidate = self.subgroup(Benign="1")
        with self.assertRaisesRegex(ValueError, "Benign support"):
            read_subgroups(self.make_csv([candidate], list(candidate)))

    def test_aggregate_confusion_counts(self):
        rows = [self.subgroup(), self.subgroup(**{"URL subgroup": "root"})]
        self.assertEqual(totals(rows), {"TN": 0, "FP": 0, "FN": 2, "TP": 6})

    def test_subgroups_validate_against_selected_test_row(self):
        candidate = self.subgroup()
        subpath = self.make_csv([candidate], list(candidate))
        comp = {"Model": "Selected C + validation threshold", "TN": "0", "FP": "0", "FN": "1", "TP": "3"}
        comparison = self.make_csv([comp], list(comp))
        self.assertEqual(compare_to_final(read_subgroups(subpath), comparison)["TP"], 3)

    def test_rejects_aggregate_mismatch(self):
        candidate = self.subgroup()
        subpath = self.make_csv([candidate], list(candidate))
        comp = {"Model": "Selected C + validation threshold", "TN": "0", "FP": "0", "FN": "2", "TP": "2"}
        comparison = self.make_csv([comp], list(comp))
        with self.assertRaisesRegex(ValueError, "do not sum"):
            compare_to_final(read_subgroups(subpath), comparison)


if __name__ == "__main__":
    unittest.main()
