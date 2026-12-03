import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_marks1063 import points1063_fixture
from swing_trading.synthetic_benchmark_marks1059 import _relative1064, _extrema1066


class ActiveExtrema1066Tests(unittest.TestCase):
    def test_exact_active_extrema_and_first_tie(self):
        rows = _relative1064(points1063_fixture())
        r = _extrema1066(rows+rows)
        self.assertEqual(r.minimum.active_return,F(-3,10))
        self.assertEqual(r.maximum.active_return,F(1,10))
        self.assertEqual(r.minimum.ordinal,1)
