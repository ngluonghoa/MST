import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import sensitivity1096
from swing_trading.synthetic_multi_regime1019 import Regime1019


class RegimeSensitivity1096Tests(unittest.TestCase):
    def test_omitted_support_not_zero_imputed(self):
        r = reports_fixture1090()
        rows = {(x.omitted_cycle,x.regime):x for x in sensitivity1096(r,2)}
        self.assertIsNone(rows[0,Regime1019.BULL].expectancy_delta)
        self.assertEqual(rows[1,Regime1019.BULL].expectancy_delta,F(0))
        self.assertEqual(rows[0,Regime1019.BULL].primary_remaining_lots,0)
        with self.assertRaises(ValueError):
            sensitivity1096(replace(r,reference=replace(r.reference,sensitivity=())),2)
