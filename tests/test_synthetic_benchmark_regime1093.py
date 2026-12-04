import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import quality1093
from swing_trading.synthetic_multi_regime1019 import Regime1019


class RegimeQuality1093Tests(unittest.TestCase):
    def test_supported_zero_vs_undefined_no_trade(self):
        rows = {x.regime:x for x in quality1093(reports_fixture1090())}
        self.assertGreater(rows[Regime1019.BULL].primary_closed,0)
        self.assertEqual(rows[Regime1019.BULL].expectancy_delta,F(0))
        self.assertEqual(rows[Regime1019.BEAR].win_rate_delta,F(0))
        self.assertIsNone(rows[Regime1019.VOLATILE].expectancy_delta)
        self.assertIsNone(rows[Regime1019.UNKNOWN].win_rate_delta)
