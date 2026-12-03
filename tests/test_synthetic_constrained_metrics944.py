import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import turnover944
from swing_trading.synthetic_shared_sale909 import lots909
from swing_trading.synthetic_constrained_cash929 import sales929


class Turnover944Tests(unittest.TestCase):
    def test_gross_executed_notional_not_net_cash_or_requested_size(self):
        replay = replay925(plan919())
        t = turnover944(replay)
        config = replay.plan.buys.budget.config
        multiplier = Fraction(config.unit_multiplier)
        self.assertEqual(t.gross_buy_notional, sum(Fraction(x.acquisition.price) * x.acquisition.shares
            for x in lots909(replay.plan.buys)) * multiplier)
        self.assertEqual(t.gross_sell_notional, sum(Fraction(x.fill.price) * x.fill.shares
            for x in sales929(replay)) * multiplier)
        self.assertEqual(t.two_sided_turnover, (t.gross_buy_notional + t.gross_sell_notional) / config.initial_cash)
        self.assertEqual(turnover944(replay925(replace(plan919(), releases=()))).gross_sell_notional, 0)
