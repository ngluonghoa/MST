import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import cash933
from test_synthetic_constrained_cash930 import cash930

class AsOf933Tests(unittest.TestCase):
    def test_future_receipts_not_spendable(self):
        c = cash930()
        before = c.replay.plan.sells.orders.calendar.cutoff
        self.assertEqual(cash933(c,before),(Fraction(42883,10),Fraction(35862,5)))
        self.assertEqual(cash933(c,c.cutoff),(Fraction(114607,10),0))
        with self.assertRaises(ValueError):
            cash933(c,c.cutoff+timedelta(seconds=1))
