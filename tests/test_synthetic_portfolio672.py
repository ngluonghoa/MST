from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import Reservation672
from test_synthetic_portfolio670 import risk670


class Reservation672Tests(unittest.TestCase):
    def test_partial_reservation_exact_cash_and_risk(self):
        r = risk670()
        q = Reservation672(r, 100)
        self.assertEqual(q.cash_reserved, 1002)
        self.assertEqual(q.risk_reserved, Fraction(1057,10))
        for n in (0, 300, 99, True):
            with self.assertRaises(ValueError):
                Reservation672(r, n)
        with self.assertRaises(ValueError):
            Reservation672(None, 100)
