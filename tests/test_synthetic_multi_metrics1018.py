import unittest
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_roundtrip1004 import samples1004
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_metrics1009 import report1018


class MultiMetricsReport1018Tests(unittest.TestCase):
    def test_bound_portfolio_report_and_assumption_digest(self):
        p = multi_cash979()
        b,s = samples1004(p.buys),samples994(p)
        r = report1018(p,b,s,0,assume_iid=False)
        nominal = report1018(p,b,s,0,assume_iid=True)
        self.assertEqual(r.roundtrip,nominal.roundtrip)
        self.assertNotEqual(r.digest,nominal.digest)
        self.assertEqual(r.realized.net_pnl,r.roundtrip.rows[-1].realized_pnl)
        self.assertEqual(r.holding.realized_shares,r.orders.sell.executed_shares)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
