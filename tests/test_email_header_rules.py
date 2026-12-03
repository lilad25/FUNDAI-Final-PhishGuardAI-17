"""Task 4: cover email header heuristics; not real SPF/DKIM verification."""
import unittest
from phishguard_core import analyze_email_header, SAFE_HEADER, RISK_HEADER


class EmailHeaderRuleTests(unittest.TestCase):
    def test_synthetic_safe_header(self):
        label, score, flags = analyze_email_header(SAFE_HEADER)
        self.assertTrue(label.startswith('SAFE'))
        self.assertIn('0 heuristic', score)
        self.assertIn('unverified', flags.lower())

    def test_synthetic_risky_header(self):
        label, score, flags = analyze_email_header(RISK_HEADER)
        self.assertTrue(label.startswith('PHISHING'))
        self.assertIn('8 heuristic', score)
        self.assertIn('Reply-To', flags)

    def test_no_authentication_results_is_inconclusive(self):
        label, _, flags = analyze_email_header('From: user@example.com\nSubject: Synthetic')
        self.assertTrue(label.startswith('INCONCLUSIVE'))
        self.assertIn('missing', flags.lower())

    def test_missing_from_field_flag(self):
        label, _, flags = analyze_email_header('Subject: Synthetic\nAuthentication-Results: mx.example; spf=pass; dkim=pass; dmarc=pass')
        self.assertTrue(label.startswith('PHISHING'))
        self.assertIn('From', flags)

    def test_reply_to_mismatch_flag(self):
        text = 'From: user@example.com\nReply-To: outsider@example.org\nSubject: Synthetic'
        label, _, flags = analyze_email_header(text)
        self.assertTrue(label.startswith('PHISHING'))
        self.assertIn('Reply-To', flags)

    def test_empty_input_rejected(self):
        self.assertEqual(analyze_email_header(' ')[0], 'INVALID INPUT')

    def test_oversized_input_rejected(self):
        self.assertEqual(analyze_email_header('From: ' + 'x' * 20000)[0], 'INVALID INPUT')

    def test_forgery_warning_is_present(self):
        self.assertIn('forged', analyze_email_header(SAFE_HEADER)[2].lower())


if __name__ == '__main__':
    unittest.main()
