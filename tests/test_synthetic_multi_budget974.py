import unittest
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import risk_path974


class MultiRisk974Tests(unittest.TestCase):
    def test_aggregate_not_per_book_risk_limit(self):
        p = multi969()
        self.assertEqual(risk_path974(p)[0], Fraction(0))
        self.assertGreater(max(risk_path974(p)), Fraction(1000))
        with self.assertRaisesRegex(ValueError, "MST_974_SHARED_RISK_LIMIT"):
            risk_path974(multi969(risk_limit=Fraction(1000)))
