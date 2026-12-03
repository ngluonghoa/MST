from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import SellPlan919
from test_synthetic_shared_sale911 import sale911


def plan919():
    s = sale911()
    return SellPlan919(s.buys,s.sells.study,s.releases)


class Plan919Tests(unittest.TestCase):
    def test_exact_sell_plan_without_assuming_all_fills(self):
        p = plan919()
        self.assertEqual(replace(p,releases=()).releases,())
        with self.assertRaises(ValueError):
            replace(p,sells=p.buys.budget.replay.study)
        with self.assertRaises(ValueError):
            replace(p,releases=(p.releases[0],p.releases[0]))
