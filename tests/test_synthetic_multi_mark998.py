import unittest
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_mark989 import report998


class MultiMarkReport998Tests(unittest.TestCase):
    def test_exact_evidence_report_and_no_market_authority(self):
        p = multi_cash979()
        s = samples994(p)
        r = report998(p,s,0)
        self.assertEqual(r,report998(p,s,0))
        self.assertNotEqual(r.digest,report998(p,s,1).digest)
        self.assertEqual(r.rows[-1].realized_pnl,r.cash_report.final.realized_pnl)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_drawdown_verified)
