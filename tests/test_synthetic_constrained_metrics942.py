import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import closed_lots940, quality942


class Quality942Tests(unittest.TestCase):
    def test_net_r_and_profit_factor_use_after_cost_closed_outcomes(self):
        replay = replay925(plan919())
        lots = closed_lots940(replay)
        q = quality942(replay)
        self.assertEqual(q.closed_count, len(lots))
        self.assertEqual(q.expectancy_net_r, sum((x.net_r for x in lots), Fraction(0)) / len(lots) if lots else None)
        self.assertEqual(q.gross_positive_net_pnl, sum((x.net_pnl for x in lots if x.net_pnl > 0), Fraction(0)))
        losses = sum((-x.net_pnl for x in lots if x.net_pnl < 0), Fraction(0))
        self.assertEqual(q.profit_factor, q.gross_positive_net_pnl / losses if losses else None)
        self.assertIsNone(quality942(replay925(replace(plan919(), releases=()))).expectancy_net_r)
