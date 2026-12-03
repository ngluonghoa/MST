from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_budget899 import trace906,metrics907
from test_synthetic_shared_budget905 import cancelled905


class Metrics907Tests(unittest.TestCase):
    def test_peaks_and_closed_partial_budget(self):
        m = metrics907(trace906(cancelled905()))
        self.assertEqual((m.acquired,m.reserved,m.cash,m.available),(400,0,Fraction(30961,5),Fraction(30961,5)))
        self.assertEqual(m.peak_reserved,6012)
        self.assertEqual(m.peak_risk,Fraction(3171,5))
