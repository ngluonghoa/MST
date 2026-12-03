import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_metrics1009 import uncertainty1017,distribution1012,rates1016
from swing_trading.synthetic_portfolio_metrics699 import nominal_wilson708


class MultiUncertainty1017Tests(unittest.TestCase):
    def test_assumption_explicit_and_global_denominator(self):
        p = multi_cash979()
        absent = uncertainty1017(p,assume_iid=False)
        self.assertIsNone(absent.closed_win_interval)
        self.assertIsNone(absent.buy_any_fill_interval)
        self.assertFalse(absent.iid_assumed_not_verified)
        d,r = distribution1012(p),rates1016(p)
        nominal = uncertainty1017(p,assume_iid=True)
        self.assertEqual(nominal.closed_win_interval,nominal_wilson708(d.wins,d.count,assume_iid=True))
        self.assertEqual(nominal.sell_any_fill_interval,
                         nominal_wilson708(r.sell.any_fill_orders,r.sell.tracked_orders,assume_iid=True))
        self.assertTrue(nominal.iid_assumed_not_verified)
        with self.assertRaises(ValueError):
            uncertainty1017(p,assume_iid="yes")
