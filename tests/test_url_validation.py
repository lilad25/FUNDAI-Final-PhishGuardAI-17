"""Task 2: input validation regression cases for the URL parser (offline)."""
import unittest
from phishguard_core import parse_url


class URLValidationTests(unittest.TestCase):
    def test_empty_whitespace_rejected(self):
        for bad in ('', ' ', '\t'):
            with self.subTest(value=repr(bad)), self.assertRaises(ValueError):
                parse_url(bad)

    def test_unsupported_protocol_rejected(self):
        for bad in ('ftp://example.com/', 'file://example.com/etc'):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                parse_url(bad)

    def test_port_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            parse_url('https://example.com:99999/path')

    def test_nonnumeric_port_rejected(self):
        with self.assertRaises(ValueError):
            parse_url('https://example.com:abc/path')

    def test_missing_host_rejected(self):
        with self.assertRaises(ValueError):
            parse_url('https:///missing-host')

    def test_bad_domain_label_rejected(self):
        for bad in ('https://-bad.example/', 'https://bad-.example/'):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                parse_url(bad)

    def test_query_is_preserved(self):
        self.assertEqual(parse_url('https://api.example.com/search?q=1')[0],
                         'api.example.com/search?q=1')

    def test_nondefault_port_is_preserved(self):
        self.assertEqual(parse_url('https://example.com:8443/a')[0],
                         'example.com:8443/a')

    def test_uppercase_scheme_accepted(self):
        self.assertEqual(parse_url('HTTPS://example.com/a')[0], 'example.com/a')


if __name__ == '__main__':
    unittest.main()
