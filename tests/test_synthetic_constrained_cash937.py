import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import reconcile937
from test_synthetic_constrained_cash930 import cash930

class Reconcile937Tests(unittest.TestCase):
    def test_no_released_holdings_no_sales_no_cash_credit(self):
        c = cash930()
        z = replace(c,replay=replay925(replace(plan919(),releases=())),receipts=())
        e = reconcile937(z)
        self.assertEqual((e.remaining_shares,e.cash,e.receivable,e.realized_pnl),(600,Fraction(42883,10),0,0))
        self.assertEqual(e.cost_equity,10000)
