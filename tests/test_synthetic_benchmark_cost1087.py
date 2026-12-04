import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_cost1086 import paired_costs1086
from swing_trading.synthetic_benchmark_cost1079 import cycles1087


class CycleCostEffects1087Tests(unittest.TestCase):
    def test_complete_cycle_effects_and_reconciliation(self):
        p = paired_costs1086()
        rows = cycles1087(p)
        self.assertEqual(tuple(r.index for r in rows),(0,1))
        self.assertEqual(sum(r.effect.net_return_delta for r in rows),p.delta.net_return_delta)
        with self.assertRaisesRegex(ValueError,"EXACT_CYCLE_INVENTORY"):
            cycles1087(replace(p,reference=replace(p.reference,cycles=p.reference.cycles[:1])))
        with self.assertRaisesRegex(ValueError,"EXACT_ADDITIVE_RETURN"):
            cycles1087(replace(p,delta=replace(p.delta,net_return_delta=F(1))))
