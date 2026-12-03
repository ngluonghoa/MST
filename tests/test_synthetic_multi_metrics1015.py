import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_constrained_metrics939 import turnover944
from swing_trading.synthetic_multi_metrics1009 import turnover1015


class MultiTurnover1015Tests(unittest.TestCase):
    def test_one_denominator_not_sum_of_account_copies(self):
        p = multi_cash979()
        t = turnover1015(p)
        rows = tuple(turnover944(b.replay) for b in p.books)
        self.assertEqual(t.initial_capital,p.buys.plan.config.initial_cash)
        self.assertEqual(t.gross_buy_notional,sum(r.gross_buy_notional for r in rows))
        self.assertEqual(t.gross_sell_notional,sum(r.gross_sell_notional for r in rows))
        self.assertEqual(t.two_sided_turnover,sum(r.two_sided_turnover for r in rows))
