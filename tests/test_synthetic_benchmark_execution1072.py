import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import quality1072, _delta1072


class PairedQuality1072Tests(unittest.TestCase):
    def test_undefined_profit_factor_and_empty_arm_are_not_zero(self):
        pairs = pairs1070()
        q = quality1072(pairs)
        self.assertEqual(q.primary,q.reference)
        self.assertEqual(q.expectancy_delta,F(0))
        empty = tuple(replace(p,reference=replace(p.reference,lots=())) for p in pairs)
        self.assertIsNone(quality1072(empty).expectancy_delta)
        self.assertIsNone(_delta1072(F(1),None))
        self.assertEqual(_delta1072(F(3),F(2)),F(1))
