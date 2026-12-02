import unittest
from swing_trading.synthetic_experiment709 import ReconciledBook713, BootstrapPolicy716, uncertainty717
from test_synthetic_experiment712 import extra_sell712


class Uncertainty717Tests(unittest.TestCase):
    def test_closed_lot_and_complete_submitted_order_uncertainty(self):
        s = ReconciledBook713(extra_sell712())
        a = uncertainty717(s,BootstrapPolicy716(1,200,False))
        b = uncertainty717(s,BootstrapPolicy716(1,200,True))
        self.assertEqual(a.moments.count,1)
        self.assertIsNone(a.nominal_win_rate_interval)
        self.assertIsNone(a.nominal_any_fill_interval)
        self.assertIsNone(b.nominal_mean_net_r_interval)
        self.assertIsNotNone(b.nominal_win_rate_interval)
        self.assertLess(b.nominal_any_fill_interval[0],2/3)
        self.assertGreater(b.nominal_any_fill_interval[1],2/3)
        self.assertFalse(b.assumption_verified)
