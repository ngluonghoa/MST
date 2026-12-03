from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import equity_attribution804
from swing_trading.synthetic_roundtrip779 import equity_rows783
from test_synthetic_roundtrip781 import marks781


class Attribution804Tests(unittest.TestCase):
    def test_mark_repricing_and_non_repricing_reconcile(self):
        e = marks781()
        ds = equity_attribution804(e)
        rows = equity_rows783(e)
        self.assertTrue(all(d.repricing==0 for d in ds))
        for d in ds:
            self.assertEqual(d.non_repricing,d.quantity_at_mark+d.settled_cash_change+d.receivables_change)
            self.assertEqual(d.total_change,d.non_repricing+d.repricing)
        self.assertEqual(sum((d.total_change for d in ds),Fraction(0)),rows[-1].equity-rows[0].equity)
