from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_sale909 import capacities913
from test_synthetic_shared_sale911 import sale911


class Capacity913Tests(unittest.TestCase):
    def test_unreleased_not_available(self):
        s = sale911()
        self.assertTrue(all(n==600 for _,_,n in capacities913(s)))
        self.assertTrue(all(n==0 for _,_,n in capacities913(replace(s,releases=()))))
