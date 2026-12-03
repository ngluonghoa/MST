import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_marks1062 import fixture1062
from swing_trading.synthetic_benchmark_marks1059 import report1068


class MarkedBenchmark1068Tests(unittest.TestCase):
    def test_full_exact_self_comparison_and_no_market_authority(self):
        r = report1068(*fixture1062())
        self.assertEqual(r.comparison.compound_delta,F(0))
        self.assertEqual(r.risk.drawdown_delta,F(0))
        self.assertEqual(r.path[-1].active_return,F(0))
        self.assertEqual(r.extrema.minimum.active_return,F(0))
        self.assertEqual(r.extrema.maximum.active_return,F(0))
        self.assertTrue(r.revisions)
        self.assertEqual(len(r.digest),64)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_drawdown_verified)
