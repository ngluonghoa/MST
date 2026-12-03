from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import allocations801
from test_synthetic_roundtrip781 import marks781


class Allocation801Tests(unittest.TestCase):
    def test_exact_weights_and_cash_reservation_separation(self):
        rows = allocations801(marks781())
        self.assertEqual(rows[0].available,1)
        self.assertEqual(rows[-1].available,1)
        self.assertTrue(any(r.reserved>0 for r in rows))
        self.assertTrue(any(r.receivables>0 for r in rows))
        for r in rows:
            self.assertEqual(r.available+r.reserved+r.receivables+
                             sum((w for _,_,w in r.instruments),Fraction(0)),1)
