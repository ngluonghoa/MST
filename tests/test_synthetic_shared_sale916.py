from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_sale909 import residual916,liquidation915
from test_synthetic_shared_sale911 import sale911


class Residual916Tests(unittest.TestCase):
    def test_exact_realized_and_residual_cost(self):
        rows = residual916(liquidation915(sale911()))
        self.assertEqual(sum(r.remaining for r in rows),0)
        self.assertEqual(sum((r.realized_cost for r in rows),Fraction(0)),Fraction(57117,10))
        self.assertTrue(all(r.original_cost==r.realized_cost+r.residual_cost for r in rows))
