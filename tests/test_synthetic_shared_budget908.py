import unittest
from swing_trading.synthetic_shared_budget899 import trace906,report908
from test_synthetic_shared_budget899 import budget899
from test_synthetic_shared_budget905 import cancelled905


class Report908Tests(unittest.TestCase):
    def test_content_bound_budget_only(self):
        a = report908(trace906(budget899()))
        self.assertEqual(a,report908(trace906(budget899())))
        self.assertNotEqual(a.digest,report908(trace906(cancelled905())).digest)
        self.assertFalse(a.real_account_verified)
        self.assertFalse(a.settlement_verified)
        self.assertEqual(a.decision,"NO_TRADE")
