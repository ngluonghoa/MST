import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import allocations939
from swing_trading.synthetic_constrained_cash929 import sales929
from swing_trading.synthetic_settled919 import report928


class Allocation939Tests(unittest.TestCase):
    def test_actual_sales_conserve_quantity_net_proceeds_and_cost(self):
        replay = replay925(plan919())
        rows = allocations939(replay)
        sales = sales929(replay)
        self.assertEqual(sum(a.shares for a in rows), 600)
        self.assertEqual(sum(a.proceeds for a in rows), sum(s.proceeds for s in sales))
        self.assertEqual(sum(a.cost for a in rows), sum(s.cost for s in sales))
        self.assertEqual(sum(a.net_pnl for a in rows), report928(replay).realized_pnl)
        self.assertTrue(all(a.modeled_risk > 0 and a.holding_seconds >= 0 for a in rows))

    def test_unreleased_shares_do_not_create_outcomes(self):
        self.assertEqual(allocations939(replay925(replace(plan919(), releases=()))), ())
        with self.assertRaises(ValueError):
            allocations939(plan919())
