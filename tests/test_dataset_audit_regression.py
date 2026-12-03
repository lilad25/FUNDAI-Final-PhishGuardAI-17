"""Regression cases for aggregate dataset auditing (synthetic inputs only)."""
import unittest
from scripts.audit_dataset import SYNTHETIC_ROWS, audit


class DatasetAuditRegressionTests(unittest.TestCase):
    def test_known_synthetic_aggregate_counts(self):
        result = audit(SYNTHETIC_ROWS)
        self.assertEqual(result['rows_read'], 6)
        self.assertEqual(result['valid_rows'], 4)
        self.assertEqual(result['duplicate_normalized_rows'], 2)
        self.assertEqual(result['urls_with_conflicting_labels'], 1)

    def test_no_urls_printed_by_aggregator(self):
        result = audit([{'URL': 'https://example.com/login?token=DO_NOT_PRINT', 'label': '0'}])
        self.assertTrue(all('DO_NOT_PRINT' not in str(x) for x in result.values()))

    def test_source_label_values_remain_distinct(self):
        rows = [{'URL': 'example.com/a', 'label': '1'}, {'URL': 'example.org/b', 'label': '0'}]
        result = audit(rows)
        self.assertEqual(result['source_benign'], 1)
        self.assertEqual(result['source_phishing'], 1)
        self.assertEqual(result['urls_with_conflicting_labels'], 0)

    def test_multiple_schemes_collapse_to_same_normalized_url(self):
        rows = [{'URL': 'https://www.example.com/', 'label': '1'}, {'URL': 'http://example.com/', 'label': '1'}]
        result = audit(rows)
        self.assertEqual(result['distinct_normalized_urls'], 1)
        self.assertEqual(result['duplicate_normalized_rows'], 1)

    def test_bad_protocol_and_missing_label_discarded(self):
        rows = [{'URL': 'ftp://example.com/', 'label': '0'}, {'URL': 'example.com/', 'label': ''}]
        result = audit(rows)
        self.assertEqual(result['valid_rows'], 0)
        self.assertEqual(result['unsupported_or_malformed_url'], 1)
        self.assertEqual(result['missing_or_invalid_label_url'], 1)


if __name__ == '__main__':
    unittest.main()
