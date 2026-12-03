import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import residual934
from test_synthetic_constrained_cash930 import cash930

class Residual934Tests(unittest.TestCase):
    def test_future_sales_not_removed_from_holdings(self):
        c = cash930()
        start = c.replay.plan.buys.budget.replay.study.orders.calendar.cutoff
        before = residual934(c,start)
        self.assertEqual(sum(r.remaining for r in before),600)
        self.assertEqual(sum(r.residual_cost for r in before),Fraction(57117,10))
        self.assertEqual(sum(r.remaining for r in residual934(c,c.cutoff)),0)
