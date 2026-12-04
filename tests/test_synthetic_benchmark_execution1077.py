import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import effects1077


class CycleNetREffects1077Tests(unittest.TestCase):
    def test_no_silent_drop_of_undefined_cycle_effects(self):
        p = pairs1070()
        r = effects1077(p)
        self.assertEqual(tuple(x.index for x in r),(0,1))
        self.assertEqual(tuple(x.expectancy_delta for x in r),(F(0),F(0)))
        altered = (replace(p[0],reference=replace(p[0].reference,lots=())),)+p[1:]
        r = effects1077(altered)
        self.assertEqual(len(r),2)
        self.assertEqual(r[0].reference_closed,0)
        self.assertIsNone(r[0].expectancy_delta)
