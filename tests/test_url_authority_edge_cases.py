"""URL hostname/authority edge cases not covered by primary tests."""
import unittest
from phishguard_core import parse_url, url_record


class URLAuthorityEdgeCaseTests(unittest.TestCase):
    def test_dotted_hostname_with_trailing_period_normalizes(self):
        self.assertEqual(parse_url('https://EXAMPLE.COM./a')[0], 'example.com/a')

    def test_empty_label_rejected(self):
        with self.assertRaises(ValueError):
            parse_url('https://bad..example/a')

    def test_double_www_prefix_normalized(self):
        self.assertEqual(parse_url('https://www.www.example.com/a')[0], 'example.com/a')

    def test_ipv6_host_with_port(self):
        self.assertEqual(parse_url('https://[2001:db8::1]:8443/a')[0], '[2001:db8::1]:8443/a')

    def test_user_information_kept_and_observed(self):
        row = url_record('https://person@sample.example/a')
        self.assertEqual(row['has_userinfo'], 1)
        self.assertIn('person@', row['url'])

    def test_domain_with_underscore_rejected(self):
        with self.assertRaises(ValueError):
            parse_url('https://bad_host.example/a')
            
    def test_mixed_case_hostname_normalizes(self):
        normalized, _, _, _ = parse_url(
            "https://Sub.Example.COM/Path"
        )
        self.assertEqual(
            normalized, "sub.example.com/Path"
        )

if __name__ == '__main__':
    unittest.main()
