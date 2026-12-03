from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_ablation839 import paired847
from test_synthetic_ablation843 import ablation843


class Pair847Tests(unittest.TestCase):
    def test_matched_executed_outcomes_only(self):
        a = ablation843()
        self.assertEqual(len(paired847(a)),3)
        self.assertEqual((paired847(a)[0].comparable_outcomes,paired847(a)[0].unchanged),(1,1))
        b = replace(a,trials=a.trials[:2]+(replace(a.trials[2],net_r=Fraction(3)),)+a.trials[3:])
        self.assertEqual((paired847(b)[0].mean_delta,paired847(b)[0].positive),(2,1))
        c = replace(a,trials=(replace(a.trials[0],net_r=None),)+a.trials[1:])
        self.assertIsNone(paired847(c)[0].mean_delta)
