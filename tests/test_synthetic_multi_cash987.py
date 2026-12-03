import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_constrained_cash929 import reconcile937
from swing_trading.synthetic_multi_cash979 import reconcile987


class MultiReconcile987Tests(unittest.TestCase):
    def test_no_duplicate_initial_capital_in_final_ledger(self):
        p = multi_cash979()
        r = reconcile987(p)
        local = tuple(reconcile937(b) for b in p.books)
        self.assertEqual(r.cash,sum(x.cash for x in local)-p.buys.plan.config.initial_cash)
        self.assertEqual(r.realized_pnl,sum(x.realized_pnl for x in local))
        self.assertEqual(r.shares,sum(x.remaining_shares for x in local))
