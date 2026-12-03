from dataclasses import replace
import unittest
from unittest.mock import patch
from swing_trading.synthetic_shared_sale909 import capacities913,lots909
from test_synthetic_shared_sale911 import sale911


class Capacity913Tests(unittest.TestCase):
    def test_unreleased_not_available(self):
        s = sale911()
        self.assertTrue(all(n==600 for _,_,n in capacities913(s)))
        self.assertTrue(all(n==0 for _,_,n in capacities913(replace(s,releases=()))))

    def test_inventory_derived_once_per_capacity_scan(self):
        s = sale911()
        with patch("swing_trading.synthetic_shared_sale909.lots909",wraps=lots909) as derive:
            self.assertTrue(capacities913(s))
            self.assertEqual(derive.call_count,2)
