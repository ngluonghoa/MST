import unittest
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_budget969 import metrics977
from swing_trading.synthetic_multi_cash979 import trace982, events981


class MultiCashTrace982Tests(unittest.TestCase):
    def test_single_cash_and_receivables_never_spendable_early(self):
        p = multi_cash979()
        rows = trace982(p)
        self.assertEqual(rows[0].cash,metrics977(p.buys).cash)
        self.assertEqual(rows[0].receivable,Fraction(0))
        for before,after,e in zip(rows,rows[1:],events981(p)):
            if e.event.kind == 0:
                self.assertEqual(after.cash,before.cash)
                self.assertEqual(after.receivable,before.receivable+e.event.proceeds)
            else:
                self.assertEqual(after.cash,before.cash+e.event.proceeds)
                self.assertEqual(after.receivable,before.receivable-e.event.proceeds)
        self.assertEqual(rows[-1].receivable,0)
