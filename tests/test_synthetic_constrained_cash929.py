import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import sales929

class Sales929Tests(unittest.TestCase):
    def test_inventory_only_actual_constrained_sales(self):
        p = plan919()
        rows = sales929(replay925(p))
        self.assertEqual(sum(r.fill.shares for r in rows),600)
        self.assertEqual(sales929(replay925(replace(p,releases=()))),())
        with self.assertRaises(ValueError):
            sales929(p)
