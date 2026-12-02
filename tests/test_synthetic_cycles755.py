import unittest
from swing_trading.synthetic_cycles749 import CycleChain752,chain_turnover755
from swing_trading.synthetic_portfolio_metrics699 import turnover705
from test_synthetic_cycles750 import second750


class Turnover755Tests(unittest.TestCase):
    def test_pooled_notional_initial_denominator(self):
        a,b = second750()
        c = CycleChain752((a,b))
        r = chain_turnover755(c)
        parts = [turnover705(x.book.book.submissions.scope) for x in (a,b)]
        self.assertEqual(r.buy_notional,sum(x.gross_buy_notional for x in parts))
        self.assertEqual(r.sell_notional,sum(x.gross_sell_notional for x in parts))
        self.assertEqual(r.two_sided_turnover,(r.buy_notional+r.sell_notional)/c.initial_cash)
        with self.assertRaises(ValueError):
            chain_turnover755(None)
