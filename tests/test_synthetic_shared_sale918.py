from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_sale909 import report918
from test_synthetic_shared_sale917 import cash917


class Report918Tests(unittest.TestCase):
    def test_pending_cash_not_spendable_and_exact_pnl(self):
        c = cash917()
        r = report918(c)
        self.assertEqual((r.remaining_shares,r.realized_pnl,r.receivable),(0,Fraction(14607,10),0))
        pending = report918(replace(c,receipts=()))
        self.assertEqual(pending.receivable,Fraction(35862,5))
        self.assertEqual(pending.cash,Fraction(42883,10))
        self.assertEqual(r.cash,Fraction(114607,10))
        self.assertFalse(r.real_settlement_verified)
        self.assertEqual(r.decision,"NO_TRADE")
