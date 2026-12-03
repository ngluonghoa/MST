import unittest
from swing_trading.synthetic_shared_sessions889 import replay895,shared_sessions898
from test_synthetic_shared_sessions892 import study892


class Report898Tests(unittest.TestCase):
    def test_global_conservation_and_no_authority(self):
        r = replay895(study892())
        a = shared_sessions898(r)
        self.assertEqual(a,shared_sessions898(r))
        self.assertEqual((a.supplied,a.filled,a.outstanding),(800,600,0))
        self.assertFalse(a.actual_exchange_priority_verified)
        self.assertFalse(a.portfolio_cash_or_settlement_verified)
        self.assertEqual(a.decision,"NO_TRADE")
