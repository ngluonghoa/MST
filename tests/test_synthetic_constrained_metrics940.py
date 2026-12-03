import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import allocations939, closed_lots940
from swing_trading.synthetic_shared_sale909 import lots909


class ClosedLot940Tests(unittest.TestCase):
    def test_only_complete_lots_enter_closed_outcome_denominator(self):
        replay = replay925(plan919())
        rows = allocations939(replay)
        closed = closed_lots940(replay)
        expected = {lot.key for lot in lots909(replay.plan.buys)
                    if sum(a.shares for a in rows if a.lot_key == lot.key) == lot.acquisition.shares}
        self.assertEqual({lot.key for lot in closed}, expected)
        for lot in closed:
            matched = tuple(a for a in rows if a.lot_key == lot.key)
            self.assertEqual(lot.net_r, sum(a.net_pnl for a in matched) / sum(a.modeled_risk for a in matched))
        self.assertEqual(closed_lots940(replay925(replace(plan919(), releases=()))), ())
