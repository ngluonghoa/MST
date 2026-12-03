import unittest
from dataclasses import replace
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark951 import marks_at951
from swing_trading.synthetic_constrained_mark949 import cutoffs949, snapshot953


class Equity953Tests(unittest.TestCase):
    def test_settlement_does_not_create_equity(self):
        e = cash930()
        start = cutoffs949(e)[0]
        first = snapshot953(e, start, marks_at951(e, start), 0)
        self.assertEqual(first.equity, first.cash + first.marked_value)
        self.assertEqual(first.equity, e.replay.plan.buys.budget.config.initial_cash
                         + first.realized_pnl + first.unrealized_pnl)
        a = snapshot953(replace(e, receipts=()), e.cutoff, (), 0)
        b = snapshot953(e, e.cutoff, (), 0)
        self.assertEqual(a.equity, b.equity)
        self.assertGreater(b.cash, a.cash)
        self.assertEqual(b.cash - a.cash, a.receivable - b.receivable)
