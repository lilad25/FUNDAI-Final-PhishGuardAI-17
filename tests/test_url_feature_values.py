"""Task 3: verify numerical feature values and feature schema (offline)."""
import unittest
from phishguard_core import FEATURES, url_record


class URLFeaturesTests(unittest.TestCase):
    def test_feature_count_and_order(self):
        row = url_record('https://example.com/a')
        self.assertEqual(list(row), ['url'] + FEATURES)
        self.assertEqual(len(FEATURES), 17)

    def test_counts_are_normalization_consistent(self):
        a = url_record('https://www.example.com/docs?q=1')
        b = url_record('example.com/docs?q=1')
        self.assertEqual(a, b)

    def test_path_and_host_lengths(self):
        r = url_record('example.com/abc')
        self.assertEqual(r['host_length'], len('example.com'))
        self.assertEqual(r['path_length'], len('/abc'))
        self.assertEqual(r['url_length'], len('example.com/abc'))

    def test_common_character_counts(self):
        r = url_record('example.com/a-b?q=2')
        self.assertEqual(r['hyphen_count'], 1)
        self.assertEqual(r['question_count'], 1)
        self.assertEqual(r['equal_count'], 1)
        self.assertEqual(r['digit_count'], 1)

    def test_encoded_character_count(self):
        self.assertEqual(url_record('example.com/a%20b')['percent_count'], 1)

    def test_ip_and_userinfo_indicators(self):
        self.assertEqual(url_record('http://192.0.2.10/')['has_ip_address'], 1)
        self.assertEqual(url_record('https://alice@example.com/')['has_userinfo'], 1)
        self.assertEqual(url_record('example.com/')['has_userinfo'], 0)

    def test_phishing_keyword_feature_is_lexical(self):
        self.assertGreater(url_record('example.com/verify-password')['suspicious_keyword_count'], 0)
        self.assertEqual(url_record('example.com/docs')['suspicious_keyword_count'], 0)

    def test_punycode_detection(self):
        r = url_record('https://bücher.example/')
        self.assertEqual(r['has_punycode'], 1)
        self.assertTrue(r['url'].startswith('xn--'))


if __name__ == '__main__':
    unittest.main()
