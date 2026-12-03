import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import equity985


class MultiEquity985Tests(unittest.TestCase):
    def test_one_initial_cash_and_settlement_neutral_equity(self):
        p = multi_cash979()
        a = equity985(p,p.buys.plan.cutoff)
        self.assertEqual(a.equity,p.buys.plan.config.initial_cash)
        self.assertEqual(a.realized_pnl,0)
        received = equity985(p,p.cutoff)
        q = multi_cash979(receive=False)
        pending = equity985(q,q.cutoff)
        self.assertEqual(received.equity,pending.equity)
        self.assertEqual(received.cash-pending.cash,pending.receivable)
