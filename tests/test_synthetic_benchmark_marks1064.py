import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_marks1063 import points1063_fixture, equity1063
from swing_trading.synthetic_benchmark_marks1059 import _relative1064, _points1063


class RelativeEquity1064Tests(unittest.TestCase):
    def test_exact_active_return_and_undefined_zero_reference_ratio(self):
        p = points1063_fixture()
        rows = _relative1064(p)
        self.assertEqual(rows[1].active_return,F(-3,10))
        self.assertEqual(rows[-1].active_return,F(1,10))
        self.assertEqual(rows[-1].relative_wealth,F(12,11))
        q = _points1063((p[0].primary,p[1].primary),(p[0].reference,equity1063(p[1].reference.at,0)),0)
        self.assertIsNone(_relative1064(q)[-1].relative_wealth)
