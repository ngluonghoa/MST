import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import order_rates946, sell_rates945


class OrderMetrics946Tests(unittest.TestCase):
    def test_side_denominators_and_combined_share_weighting(self):
        replay = replay925(replace(plan919(), releases=()))
        m = order_rates946(replay)
        self.assertEqual(m.sell, sell_rates945(replay))
        self.assertEqual(m.buy.tracked_orders, len(replay.plan.buys.budget.replay.study.orders.contenders))
        self.assertGreater(m.buy.executed_shares, 0)
        self.assertEqual(m.sell.executed_shares, 0)
        self.assertEqual(m.combined.tracked_orders, m.buy.tracked_orders + m.sell.tracked_orders)
        self.assertEqual(m.combined.requested_shares, m.buy.requested_shares + m.sell.requested_shares)
        self.assertEqual(m.combined.share_fill_rate,
            Fraction(m.buy.executed_shares + m.sell.executed_shares, m.combined.requested_shares))
