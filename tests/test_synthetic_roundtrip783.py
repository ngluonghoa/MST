import unittest
from swing_trading.synthetic_roundtrip779 import equity_rows783
from test_synthetic_roundtrip781 import marks781


class EquityRows783Tests(unittest.TestCase):
    def test_reserved_cash_not_double_counted_and_receivable_not_spendable(self):
        rows = equity_rows783(marks781())
        self.assertTrue(any(r.reserved_cash>0 for r in rows))
        self.assertTrue(any(r.receivables>0 for r in rows))
        self.assertTrue(all(r.settled_cash==r.available_cash+r.reserved_cash for r in rows))
        self.assertTrue(all(r.equity==r.settled_cash+r.receivables+r.marked_holdings for r in rows))
        self.assertEqual(rows[-1].receivables,0)
