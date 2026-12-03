import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import allocations939, holding943
from swing_trading.synthetic_settled919 import report928


class Holding943Tests(unittest.TestCase):
    def test_realized_shares_weight_duration_and_residual_is_explicit(self):
        replay = replay925(plan919())
        rows = allocations939(replay)
        h = holding943(replay)
        self.assertEqual(h.realized_shares, 600)
        self.assertEqual(h.remaining_shares, report928(replay).remaining_holdings)
        self.assertEqual(h.weighted_mean_seconds, sum(a.holding_seconds * a.shares for a in rows) / 600)
        self.assertEqual(h.min_seconds, min(a.holding_seconds for a in rows))
        self.assertEqual(h.max_seconds, max(a.holding_seconds for a in rows))
        self.assertIsNone(holding943(replay925(replace(plan919(), releases=()))).weighted_mean_seconds)
