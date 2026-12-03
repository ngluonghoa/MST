import unittest
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976, metrics977


class MultiMetrics977Tests(unittest.TestCase):
    def test_one_initial_cash_and_exact_final_lifecycle(self):
        p = multi969()
        m = metrics977(trace976(p))
        self.assertEqual(m.cash, p.config.initial_cash - Fraction(57117, 5))
        self.assertEqual(m.reserved, 0)
        self.assertEqual(m.acquired, 1200)
        self.assertEqual(m.available, m.cash)
        self.assertEqual(m.peak_active, 2)
        self.assertGreater(m.peak_reserved, 0)
        self.assertLessEqual(m.minimum_available, m.available)
