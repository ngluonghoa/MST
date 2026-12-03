import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_marks1063 import points1063_fixture
from swing_trading.synthetic_benchmark_marks1059 import _risk1065


class PairedRisk1065Tests(unittest.TestCase):
    def test_observed_drawdown_not_terminal_return(self):
        r = _risk1065(points1063_fixture())
        self.assertEqual(r.primary.maximum,F(1,5))
        self.assertEqual(r.reference.maximum,F(0))
        self.assertEqual(r.drawdown_delta,F(1,5))
