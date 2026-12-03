import unittest
from fractions import Fraction as F
from dataclasses import replace
from swing_trading.synthetic_chain_benchmark1049 import Return1053, _continuity1054


def rows1054():
    return (Return1053(0,F(100),F(120),F(100),F(110)),
            Return1053(1,F(120),F(108),F(110),F(121)))


class PairedContinuity1054Tests(unittest.TestCase):
    def test_exact_order_and_both_arms_continuity(self):
        rows = rows1054()
        _continuity1054(rows)
        for bad in ((),tuple(reversed(rows)),(rows[0],replace(rows[1],reference_open=F(111))),
                    (replace(rows[0],reference_open=F(99)),rows[1])):
            with self.assertRaises(ValueError):
                _continuity1054(bad)
