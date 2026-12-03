from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_budget899 import reserve_prefix903
from test_synthetic_shared_budget899 import budget899


class Reserve903Tests(unittest.TestCase):
    def test_aggregate_reserve_not_independent_per_order(self):
        b = budget899()
        self.assertEqual(reserve_prefix903(b).reserved(b.risks),6012)
        for changes in ({"initial_cash":Fraction(5000)},{"risk_limit":Fraction(500)}):
            with self.assertRaises(ValueError):
                reserve_prefix903(replace(b,config=replace(b.config,**changes)))
