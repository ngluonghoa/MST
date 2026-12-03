import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import report988


class MultiCashReport988Tests(unittest.TestCase):
    def test_exact_report_no_historical_or_settlement_authority(self):
        p = multi_cash979()
        r = report988(p)
        self.assertEqual(r,report988(p))
        self.assertEqual(r.final,r.curve[-1])
        self.assertNotEqual(r.digest,report988(multi_cash979(receive=False)).digest)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.real_settlement_verified)
        self.assertFalse(r.historical_performance_verified)
