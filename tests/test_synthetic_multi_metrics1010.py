import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import reconcile987
from swing_trading.synthetic_multi_metrics1009 import realized1010


class MultiRealized1010Tests(unittest.TestCase):
    def test_realized_after_cost_and_receipt_independence(self):
        p = multi_cash979()
        r = realized1010(p)
        self.assertEqual(r.shares,1200)
        self.assertEqual(r.net_pnl,r.proceeds-r.acquisition_cost)
        self.assertEqual(r.net_pnl,reconcile987(p).realized_pnl)
        self.assertEqual(r,realized1010(multi_cash979(receive=False)))
