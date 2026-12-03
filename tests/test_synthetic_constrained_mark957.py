import unittest
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from swing_trading.synthetic_constrained_mark949 import curve954, metrics957


class MarkMetrics957Tests(unittest.TestCase):
    def test_separate_return_base_and_liquidity(self):
        e = cash930()
        samples = samples954(e)
        rows = curve954(e, samples, 0)
        r = metrics957(e, samples, 0)
        self.assertEqual(r.opening_equity, rows[0].equity)
        self.assertEqual(r.closing_equity, rows[-1].equity)
        self.assertEqual(r.window_return, (rows[-1].equity - rows[0].equity) / rows[0].equity)
        self.assertEqual(r.ending_realized + r.ending_unrealized,
                         r.closing_equity - e.replay.plan.buys.budget.config.initial_cash)
        self.assertEqual(r.minimum_cash, min(row.cash for row in rows))
        self.assertEqual(r.maximum_receivable, max(row.receivable for row in rows))
        self.assertGreater(r.maximum_receivable, 0)
