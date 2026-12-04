import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_bundle1100 import views_fixture1100
from swing_trading.synthetic_benchmark_bundle1099 import cost1102


class CostReconcile1102Tests(unittest.TestCase):
    def test_no_hidden_cost_or_cash_mismatch(self):
        v = views_fixture1100()
        self.assertEqual(cost1102(v),F(0))
        p = v.costs.paired
        def alter(a):
            return replace(v,costs=replace(v.costs,paired=replace(p,primary=a)))
        with self.assertRaisesRegex(ValueError,"EXACT_COST_CYCLE_INVENTORY"):
            cost1102(alter(replace(p.primary,cycles=())))
        with self.assertRaisesRegex(ValueError,"EXACT_ARM_CASH"):
            cost1102(alter(replace(p.primary,initial_cash=F(1))))
        c = p.primary.cycles[0]
        with self.assertRaisesRegex(ValueError,"EXACT_CYCLE_CASH"):
            cost1102(alter(replace(p.primary,cycles=(replace(c,totals=replace(c.totals,total_cost=c.totals.total_cost+1)),)+p.primary.cycles[1:])))
