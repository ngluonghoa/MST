import unittest
from fractions import Fraction
from swing_trading.synthetic_shared_budget899 import _prefix904
from test_synthetic_shared_budget899 import budget899


class Fill904Tests(unittest.TestCase):
    def test_acquisition_preserves_risk_and_exact_cash(self):
        b = budget899()
        s = _prefix904(b)
        self.assertEqual(tuple(x.acquired_shares for x in s.balances),(300,300))
        self.assertEqual(s.reserved(b.risks),0)
        self.assertEqual(s.cash(b.config),Fraction(42883,10))
        self.assertEqual(s.risk(b.risks),Fraction(3171,5))
