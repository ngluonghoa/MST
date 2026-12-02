from dataclasses import replace
from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import PositionLot673
from test_synthetic_execution659 import D
from test_synthetic_execution663 import liquidity663
from test_synthetic_portfolio669 import proof669
from test_synthetic_portfolio670 import risk670


def lot673():
    r = risk670()
    return PositionLot673(r, proof669(r.order, r.terms))


class Lot673Tests(unittest.TestCase):
    def test_after_cost_acquisition_and_gap_invalidation(self):
        lot = lot673()
        self.assertEqual(lot.acquisition_cost, Fraction(95195,100))
        self.assertEqual(lot.reserved_risk, Fraction(1057,10))
        for changes in ({"risk": None}, {"proof": None},
                        {"proof": proof669()}, {"proof": proof669(lot.risk.order, lot.risk.terms,
                         quotes=(replace(liquidity663(), price=D("9")),))}):
            with self.assertRaises(ValueError):
                replace(lot, **changes)
