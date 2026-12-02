from dataclasses import replace
import unittest

from swing_trading.synthetic_execution659 import simulate_fill665
from test_synthetic_execution659 import T
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663


class Partial665Tests(unittest.TestCase):
    def test_partial_whole_lots_and_no_real_fill(self):
        o, v, s, q = order660(), terms661(), session662(), liquidity663()
        def fill(remaining, quote=q):
            return simulate_fill665(o, v, s, (quote,), T,
                                    remaining=remaining, complete_inventory=True)
        f = fill(200, replace(q, available_shares=199))
        self.assertEqual(f.shares, 100)
        self.assertFalse(f.externally_verified_fill)
        self.assertEqual(fill(100, replace(q, available_shares=300)).shares, 100)
        self.assertIsNone(fill(0))
        self.assertIsNone(fill(200, replace(q, available_shares=0)))
        for n in (-100, 300, 99, True):
            with self.assertRaises(ValueError):
                fill(n)
