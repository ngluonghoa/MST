import unittest
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976, report978


class MultiReport978Tests(unittest.TestCase):
    def test_exact_report_digest_and_no_authority(self):
        t = trace976(multi969())
        r = report978(t)
        self.assertEqual(r, report978(t))
        self.assertNotEqual(r.digest, report978(trace976(multi969(initial_cash=Fraction(21000)))).digest)
        self.assertEqual(r.decision, "NO_TRADE")
        self.assertFalse(r.real_account_verified)
        self.assertFalse(r.actual_exchange_priority_verified)
        self.assertFalse(r.settlement_verified)
