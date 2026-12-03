import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import sell_rates945
from swing_trading.synthetic_settled919 import report928


class FillRates945Tests(unittest.TestCase):
    def test_constrained_zero_and_partial_fills_remain_in_denominator(self):
        replay = replay925(plan919())
        r = sell_rates945(replay)
        totals = report928(replay)
        self.assertEqual(r.tracked_orders, len(replay.plan.sells.orders.contenders))
        self.assertEqual(r.requested_shares, totals.requested)
        self.assertEqual(r.executed_shares, totals.filled)
        self.assertEqual(r.share_fill_rate, Fraction(totals.filled, totals.requested))
        self.assertEqual(r.fully_filled_orders + r.partial_orders + r.zero_fill_orders, r.tracked_orders)
        empty = sell_rates945(replay925(replace(plan919(), releases=())))
        self.assertEqual(empty.zero_fill_orders, empty.tracked_orders)
        self.assertEqual(empty.share_fill_rate, 0)
