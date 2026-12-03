"""Task 5: test URL analysis output with a stub model (no model load/internet)."""
import unittest
import numpy as np
from phishguard_core import analyze_url, FEATURES


class FakeModel:
    def __init__(self, risk):
        self.risk = float(risk)
        self.seen = None

    def predict_proba(self, frame):
        self.seen = frame.copy()
        return np.array([[1-self.risk, self.risk]])


class URLPredictionContractTests(unittest.TestCase):
    def test_score_above_threshold_is_high_risk(self):
        fake = FakeModel(.8)
        label, score, notes = analyze_url('https://example.com/login', fake, .5)
        self.assertTrue(label.startswith('PHISHING'))
        self.assertIn('80.00%', score)
        self.assertEqual(list(fake.seen), ['url'] + FEATURES)
        self.assertIn('not calibrated', score)

    def test_score_below_threshold_is_not_verified_safe(self):
        label, _, _ = analyze_url('https://example.com/', FakeModel(.2), .5)
        self.assertTrue(label.startswith('SAFE'))
        self.assertIn('not verified', label.lower())

    def test_at_threshold_classifies_high_risk(self):
        label, _, _ = analyze_url('https://example.com/', FakeModel(.5), .5)
        self.assertTrue(label.startswith('PHISHING'))

    def test_invalid_input_never_reaches_model(self):
        fake = FakeModel(.9)
        label, _, _ = analyze_url('ftp://example.com', fake, .5)
        self.assertEqual(label, 'INVALID INPUT')
        self.assertIsNone(fake.seen)

    def test_ip_address_appears_in_observed_flags(self):
        _, _, flags = analyze_url('http://192.0.2.10/verify-account', FakeModel(.99), .5)
        self.assertIn('IP address', flags)
        self.assertIn('HTTP', flags)

    def test_no_warning_signs_does_not_assert_safety(self):
        _, _, flags = analyze_url('https://example.com/', FakeModel(.1), .5)
        self.assertIn('does not establish safety', flags)


if __name__ == '__main__':
    unittest.main()
