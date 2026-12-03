import unittest
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from test_synthetic_multi_roundtrip1002 import marks_at1002
from swing_trading.synthetic_multi_budget969 import trace976
from swing_trading.synthetic_multi_roundtrip999 import point1003,cutoffs999


class MultiBuyPoint1003Tests(unittest.TestCase):
    def test_one_cash_and_exact_marked_positions(self):
        t = trace976(multi969())
        for at in cutoffs999(t):
            p = point1003(t,at,marks_at1002(t,at),0)
            self.assertEqual(p.equity,p.balance.available+p.balance.reserved+p.marked_value)
            self.assertEqual(p.equity,t.plan.config.initial_cash+p.unrealized_pnl)
        self.assertEqual(point1003(t,t.plan.cutoff,marks_at1002(t,t.plan.cutoff),0).marked_value,Fraction(12000))
