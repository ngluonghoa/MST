import unittest
from test_synthetic_multi_cycles1032 import chain1032
from swing_trading.synthetic_multi_cycles1029 import turnover1035
from swing_trading.synthetic_multi_metrics1009 import turnover1015


class ChainTurnover1035Tests(unittest.TestCase):
    def test_cumulative_denominator_not_replenished_capital(self):
        c = chain1032()
        r = turnover1035(c)
        self.assertEqual(r.initial_cash,c.initial_cash)
        self.assertEqual(r.buy_notional,sum(turnover1015(x.plan).gross_buy_notional for x in c.cycles))
        self.assertEqual(r.two_sided_turnover,(r.buy_notional+r.sell_notional)/c.initial_cash)
