from fractions import Fraction
import unittest
from swing_trading.synthetic_experiment709 import ReconciledBook713, lifecycle_metrics714
from test_synthetic_experiment712 import extra_sell712
from test_synthetic_experiment711 import book711


class LifecycleMetrics714Tests(unittest.TestCase):
    def test_full_denominator_includes_zero_fill_sell(self):
        a = lifecycle_metrics714(ReconciledBook713(book711()))
        b = lifecycle_metrics714(ReconciledBook713(extra_sell712()))
        self.assertEqual((a.partial_orders,a.open_orders),(2,0))
        self.assertEqual((b.partial_orders,b.open_orders),(2,1))
        self.assertEqual(b.rates.any_fill_rate,Fraction(2,3))
        self.assertEqual(b.rates.share_fill_rate,Fraction(1,3))
        self.assertEqual(b.rates.zero_fill_orders,1)
        with self.assertRaises(ValueError):
            lifecycle_metrics714(None)
