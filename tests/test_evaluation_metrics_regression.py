"""Recompute phishing classification metrics from synthetic confusion matrices."""
import unittest
from scripts.audit_model_results import compute, validate_row


class EvaluationMetricsRegressionTests(unittest.TestCase):
    def test_perfect_classification_has_unit_scores(self):
        m = compute(20, 0, 0, 5)
        for key in ('Accuracy', 'Precision', 'Recall', 'F1'):
            self.assertEqual(m[key], 1)
        self.assertEqual(m['FPR'], 0)
        self.assertEqual(m['FNR'], 0)

    def test_known_confusion_matrix(self):
        m = compute(80, 20, 10, 30)
        self.assertAlmostEqual(m['Accuracy'], 110 / 140)
        self.assertAlmostEqual(m['Precision'], 30 / 50)
        self.assertAlmostEqual(m['Recall'], 30 / 40)
        self.assertAlmostEqual(m['FPR'], 20 / 100)
        self.assertAlmostEqual(m['FNR'], 10 / 40)

    def test_rejects_incorrect_metric_with_recomputed_values(self):
        base = compute(80, 20, 10, 30)
        row = {'Model': 'synthetic', 'TN': '80', 'FP': '20', 'FN': '10', 'TP': '30'}
        row.update({key: repr(value) for key, value in base.items()})
        self.assertEqual(validate_row(row)[1], 140)
        row['Recall'] = '0.99'
        with self.assertRaises(ValueError):
            validate_row(row)

    def test_negative_count_is_rejected(self):
        base = compute(0, 0, 1, 1)
        row = {'Model': 'bad', 'TN': '-1', 'FP': '0', 'FN': '1', 'TP': '1'}
        row.update({key: repr(value) for key, value in base.items()})
        with self.assertRaises(ValueError):
            validate_row(row)


if __name__ == '__main__':
    unittest.main()
