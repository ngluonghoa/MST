import unittest
from datetime import timedelta
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from swing_trading.synthetic_constrained_mark949 import cutoffs949, inventory950


class Inventory950Tests(unittest.TestCase):
    def test_residual_only_and_exact_cost(self):
        e = cash930()
        start = cutoffs949(e)[0]
        holdings = inventory950(e, start)
        self.assertEqual(sum(h.shares for h in holdings), 600)
        self.assertEqual(sum(h.cost for h in holdings), Fraction(57117, 10))
        self.assertEqual(inventory950(e, e.cutoff), ())
        with self.assertRaises(ValueError):
            inventory950(e, start - timedelta(seconds=1))
