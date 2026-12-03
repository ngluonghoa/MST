import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import closed_lots940, distribution941


class Distribution941Tests(unittest.TestCase):
    def test_closed_lot_distribution_and_empty_denominator(self):
        replay = replay925(plan919())
        lots = closed_lots940(replay)
        r = distribution941(replay)
        self.assertEqual((r.wins, r.losses, r.flats), (sum(x.net_pnl > 0 for x in lots),
            sum(x.net_pnl < 0 for x in lots), sum(x.net_pnl == 0 for x in lots)))
        empty = distribution941(replay925(replace(plan919(), releases=())))
        self.assertEqual(empty.count, 0)
        self.assertIsNone(empty.win_rate)
