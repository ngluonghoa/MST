import unittest
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark991 import marks_at991
from swing_trading.synthetic_multi_mark989 import snapshot993


class MultiMarkEquity993Tests(unittest.TestCase):
    def test_shared_equity_and_pending_receipt_neutrality(self):
        p = multi_cash979()
        at = p.buys.plan.cutoff
        row = snapshot993(p,at,marks_at991(p,at),0)
        self.assertEqual(row.equity,p.buys.plan.config.initial_cash+row.unrealized_pnl)
        q = multi_cash979(receive=False)
        a = snapshot993(p,p.cutoff,(),0)
        b = snapshot993(q,q.cutoff,(),0)
        self.assertEqual(a.equity,b.equity)
        self.assertGreater(a.cash,b.cash)
