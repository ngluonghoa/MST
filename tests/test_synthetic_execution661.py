from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import VenueTerms661
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660


def terms661():
    return VenueTerms661("HOSE", "fee-v1", T, T, T + timedelta(days=2),
                         100, D("0.1"), D("8"), D("12"), D("0.001"),
                         D("0.002"), D("0.001"), D("0.01"))


class Venue661Tests(unittest.TestCase):
    def test_causal_dated_costs_and_price_grid(self):
        v, o = terms661(), order660()
        self.assertTrue(v.permits(o, T))
        self.assertFalse(v.permits(o, T + timedelta(days=2)))
        self.assertFalse(replace(v, known_utc=T+timedelta(seconds=1)).permits(o, T))
        self.assertFalse(replace(v, venue="HNX").permits(o, T))
        self.assertFalse(v.permits(replace(o, shares=101), T))
        for price in ("0", "7", "10.05", "13"):
            self.assertFalse(v.price_valid(D(price)))
        for changes in ({"revision": ""}, {"effective_until": T}, {"lot": 0},
                        {"tick": D("0")}, {"lower": D("13")}, {"buy_fee": D("1")},
                        {"sell_tax": D("-1")}, {"slippage_per_share": D("-1")}):
            with self.assertRaises(ValueError):
                replace(v, **changes)
