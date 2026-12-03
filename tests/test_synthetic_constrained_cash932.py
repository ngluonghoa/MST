import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import trace932
from test_synthetic_constrained_cash930 import cash930

class Trace932Tests(unittest.TestCase):
    def test_only_received_cash_is_spendable(self):
        c = cash930()
        pending = trace932(replace(c,receipts=()))[-1]
        final = trace932(c)[-1]
        self.assertEqual((pending.cash,pending.receivable),(Fraction(42883,10),Fraction(35862,5)))
        self.assertEqual((final.cash,final.receivable),(Fraction(114607,10),0))
