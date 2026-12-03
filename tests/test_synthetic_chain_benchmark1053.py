import unittest
from fractions import Fraction as F
from dataclasses import replace
from swing_trading.synthetic_chain_benchmark1049 import Return1053


class PairedReturn1053Tests(unittest.TestCase):
    def test_exact_after_cost_return_and_differing_capital_denominator(self):
        r = Return1053(0,F(100),F(120),F(200),F(220))
        self.assertEqual(r.primary_return,F(1,5))
        self.assertEqual(r.reference_return,F(1,10))
        self.assertEqual(r.delta,F(1,10))
        for change in ({"primary_open":F(0)},{"reference_close":1},{"cycle_index":True}):
            with self.assertRaises(ValueError):
                replace(r, **change)
