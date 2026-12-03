"""Edge tests for *reported* SPF/DKIM/DMARC states; not live verification."""
import unittest
from phishguard_core import analyze_email_header


class EmailAuthenticationEdgeCases(unittest.TestCase):
    def test_softfail_spf_warns(self):
        value = 'From: user@example.com\nAuthentication-Results: mx.example; spf=softfail; dkim=pass; dmarc=pass'
        result, _, flags = analyze_email_header(value)
        self.assertTrue(result.startswith('PHISHING'))
        self.assertIn('SPF', flags)

    def test_permerror_dmarc_warns(self):
        value = 'From: user@example.com\nAuthentication-Results: mx.example; spf=pass; dkim=pass; dmarc=permerror'
        result, _, flags = analyze_email_header(value)
        self.assertTrue(result.startswith('PHISHING'))
        self.assertIn('DMARC', flags)

    def test_same_domain_reply_to_not_marked_mismatch(self):
        value = 'From: user@example.com\nReply-To: help@example.com\nAuthentication-Results: mx.example; spf=pass; dkim=pass; dmarc=pass'
        result, _, flags = analyze_email_header(value)
        self.assertTrue(result.startswith('SAFE'))
        self.assertNotIn('Reply-To domain differs', flags)

    def test_duplicate_from_headers_are_ambiguous(self):
        value = 'From: user@example.com\nFrom: duplicate@example.com\nSubject: synthetic'
        result, _, flags = analyze_email_header(value)
        self.assertTrue(result.startswith('PHISHING'))
        self.assertIn('ambiguous From', flags)

    def test_only_sender_without_auth_is_inconclusive(self):
        value = 'From: user@example.com\nSubject: synthetic'
        result, _, flags = analyze_email_header(value)
        self.assertTrue(result.startswith('INCONCLUSIVE'))
        self.assertIn('forged', flags)
        
    def test_spf_temperror_is_inconclusive(self):
        header = (
            "From: user@example.com\n"
            "Authentication-Results: mx.example; "
            "spf=temperror; dkim=pass; dmarc=pass"
        )
        result, _, _ = analyze_email_header(header)
        self.assertTrue(
            result.startswith("INCONCLUSIVE")
        )

if __name__ == '__main__':
    unittest.main()
