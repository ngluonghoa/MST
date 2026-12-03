import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import equity935
from test_synthetic_constrained_cash930 import cash930

class Equity935Tests(unittest.TestCase):
    def test_receipt_changes_cash_not_cost_equity(self):
        c = cash930()
        a,b = equity935(replace(c,receipts=()),c.cutoff),equity935(c,c.cutoff)
        self.assertEqual((a.cost_equity,b.cost_equity),(Fraction(114607,10),Fraction(114607,10)))
        self.assertEqual(a.realized_pnl,Fraction(14607,10))
        self.assertNotEqual(a.cash,b.cash)
