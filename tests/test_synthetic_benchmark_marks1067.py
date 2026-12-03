import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_marks1062 import paths1062
from swing_trading.synthetic_benchmark_marks1059 import cycles1067


class CycleRisk1067Tests(unittest.TestCase):
    def test_cycle_metrics_preserve_settled_self_comparison(self):
        p = paths1062()
        rows = cycles1067(p)
        self.assertEqual(len(rows),len(p.primary.reports))
        self.assertTrue(all(r.returns.delta==F(0) and r.risk.drawdown_delta==F(0) for r in rows))
        self.assertEqual(rows[-1].returns.primary_close,p.primary.rows[-1].equity)
