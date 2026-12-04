import unittest
from fractions import Fraction as F
from dataclasses import replace
from functools import lru_cache
from test_synthetic_chain_benchmark1050 import study1050
from test_synthetic_benchmark_cost1084 import chain_costs1084
from swing_trading.synthetic_benchmark_cost1079 import paired1086, delta1086


@lru_cache(maxsize=1)
def paired_costs1086():
    return paired1086(study1050())


class PairedCostDelta1086Tests(unittest.TestCase):
    def test_nonzero_cost_drag_and_self_control(self):
        p = paired_costs1086()
        self.assertEqual(p.delta.net_return_delta,F(0))
        t = chain_costs1084().totals
        a = replace(t,total_cost=t.total_cost+3,net_pnl=t.net_pnl-3)
        d = delta1086(a,t,F(100))
        self.assertEqual(d.gross_return_delta,F(0))
        self.assertEqual(d.cost_return_delta,F(3,100))
        self.assertEqual(d.net_return_delta,F(-3,100))
        with self.assertRaisesRegex(ValueError,"EXACT_GROSS_NET_EFFECT"):
            delta1086(replace(a,net_pnl=t.net_pnl),t,F(100))
        with self.assertRaisesRegex(ValueError,"COMMON_POSITIVE_CAPITAL"):
            delta1086(a,t,F(0))
