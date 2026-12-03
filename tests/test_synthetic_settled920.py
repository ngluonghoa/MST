from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import capacity920
from test_synthetic_settled919 import plan919


class Capacity920Tests(unittest.TestCase):
    def test_missing_release_is_zero_capacity(self):
        p = plan919()
        self.assertTrue(all(n==600 for _,n in capacity920(p)))
        self.assertTrue(all(n==0 for _,n in capacity920(replace(p,releases=()))))
