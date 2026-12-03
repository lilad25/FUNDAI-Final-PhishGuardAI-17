"""Regression tests for PhishGuard URL parsing, normalization, and feature extraction.

Run at the project root:
    python -m unittest discover -s tests -p 'test_*.py' -v

These tests use synthetic or public example URLs. They do not fetch any URL.
"""

import unittest

from phishguard_core import FEATURES, parse_url, url_record


class URLPreprocessingTests(unittest.TestCase):
    def test_same_url_with_scheme_and_www(self):
        inputs = [
            "example.com/docs?a=1",
            "https://www.example.com/docs?a=1",
            "http://example.com/docs?a=1",
        ]
        self.assertEqual(
            [parse_url(value)[0] for value in inputs],
            ["example.com/docs?a=1"] * 3,
        )

    def test_preserves_subdomains(self):
        normalized, host, _, _ = parse_url("https://mail.example.com/inbox")
        self.assertEqual(normalized, "mail.example.com/inbox")
        self.assertEqual(host, "mail.example.com")

    def test_preserves_query_and_fragment(self):
        normalized, _, _, _ = parse_url("https://example.com/a?q=test#section")
        self.assertEqual(normalized, "example.com/a?q=test#section")

    def test_ip_address_is_flagged(self):
        record = url_record("http://192.0.2.10/verify-account")
        self.assertEqual(record["has_ip_address"], 1)
        self.assertGreater(record["suspicious_keyword_count"], 0)

    def test_ipv6_hostname_is_flagged(self):
        normalized, _, _, is_ip = parse_url("http://[2001:db8::1]/path")
        self.assertEqual(normalized, "[2001:db8::1]/path")
        self.assertTrue(is_ip)

    def test_internationalized_hostname_uses_idna(self):
        record = url_record("https://bücher.example/")
        self.assertEqual(record["url"], "xn--bcher-kva.example/")
        self.assertEqual(record["has_punycode"], 1)

    def test_user_information_is_detected(self):
        record = url_record("https://alice@example.com/login")
        self.assertEqual(record["has_userinfo"], 1)
        self.assertEqual(record["at_count"], 1)

    def test_missing_scheme_gets_default_path(self):
        self.assertEqual(parse_url("example.com")[0], "example.com/")

    def test_rejects_non_http_protocol(self):
        with self.assertRaises(ValueError):
            parse_url("ftp://example.com/file")

    def test_rejects_spaces(self):
        with self.assertRaises(ValueError):
            parse_url("https://example.com/bad path")

    def test_rejects_backslash(self):
        with self.assertRaises(ValueError):
            parse_url("https://example.com\\login")

    def test_rejects_missing_hostname(self):
        with self.assertRaises(ValueError):
            parse_url("https://")

    def test_rejects_overlong_input(self):
        with self.assertRaises(ValueError):
            parse_url("https://example.com/" + "x" * 8200)

    def test_feature_vector_matches_declared_order(self):
        record = url_record("https://example.com/a?b=1")
        self.assertEqual(list(record.keys()), ["url"] + FEATURES)
        self.assertEqual(len(FEATURES), 17)

    def test_explicit_url_suffix_retained(self):
        record = url_record("https://sub.example.com:8443/a?x=3")
        self.assertEqual(record["url"], "sub.example.com:8443/a?x=3")


if __name__ == "__main__":
    unittest.main()
