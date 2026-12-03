from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_budget899 import fill_cost900
from test_synthetic_shared_budget899 import budget899
from test_synthetic_execution659 import D


class Cost900Tests(unittest.TestCase):
    def test_exact_fill_cost_and_stop(self):
        b = budget899()
        self.assertEqual(sum(x[2] for x in fill_cost900(b)),Fraction(57117,10))
        r = replace(b.risks[0],stop=D("9.6"))
        with self.assertRaises(ValueError):
            fill_cost900(replace(b,risks=(r,b.risks[1])))
