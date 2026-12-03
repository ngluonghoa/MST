from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import first_quote924
from test_synthetic_settled919 import plan919


class Quote924Tests(unittest.TestCase):
    def test_explicit_zero_settled_capacity_and_unallocated_liquidity(self):
        p = plan919()
        a = first_quote924(p)
        b = first_quote924(replace(p,releases=()))
        self.assertEqual((a.supplied,a.settled_before,a.filled,a.unallocated),(300,600,300,0))
        self.assertEqual((b.supplied,b.settled_before,b.filled,b.unallocated),(300,0,0,300))
