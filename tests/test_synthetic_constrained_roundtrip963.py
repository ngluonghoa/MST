import unittest
from fractions import Fraction
from test_synthetic_shared_sale909 import buys909
from test_synthetic_constrained_roundtrip962 import buy_marks_at962
from swing_trading.synthetic_constrained_roundtrip959 import buy_cutoffs959, buy_point963


class BuyPoint963Tests(unittest.TestCase):
    def test_reserved_cash_remains_an_equity_asset(self):
        t = buys909()
        points = tuple(buy_point963(t, at, buy_marks_at962(t, at), 0) for at in buy_cutoffs959(t))
        self.assertEqual(points[0].balance.acquired, 300)
        self.assertEqual(points[0].equity, t.budget.config.initial_cash + points[0].unrealized_pnl)
        self.assertTrue(any(x.reserved(t.budget.risks) > 0 for x in t.states))
        for p in points:
            self.assertEqual(p.equity, p.balance.available + p.balance.reserved + p.marked_value)
            self.assertEqual(p.equity, t.budget.config.initial_cash + p.unrealized_pnl)
        self.assertEqual(points[-1].marked_value, Fraction(6000))
