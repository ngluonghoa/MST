from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sale909 import Release910,visible910,lots909
from test_synthetic_shared_sale909 import buys909
from test_synthetic_execution659 import T


def releases910():
    return tuple(Release910(l.key,4,T+timedelta(days=2),"fixture-release") for l in lots909(buys909()))


class Release910Tests(unittest.TestCase):
    def test_known_and_released_both_required(self):
        lot = lots909(buys909())[0]
        r = releases910()[0]
        self.assertFalse(visible910(r,lot,3,T+timedelta(days=3)))
        self.assertFalse(visible910(r,lot,4,T+timedelta(days=1)))
        self.assertTrue(visible910(r,lot,4,T+timedelta(days=3)))
        with self.assertRaises(ValueError):
            visible910(replace(r,key=("foreign","lot")),lot,4,T+timedelta(days=3))
