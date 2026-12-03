import unittest
from test_synthetic_multi_cycles1032 import chain1032
from swing_trading.synthetic_multi_cycles1029 import cash1033
from swing_trading.synthetic_multi_metrics1009 import realized1010


class MultiChainCash1033Tests(unittest.TestCase):
    def test_exact_compounded_cash_not_sum_of_cycle_percentages(self):
        c = chain1032()
        r = cash1033(c)
        self.assertEqual(c.final_cash-c.initial_cash,sum(realized1010(x.plan).net_pnl for x in c.cycles))
        self.assertEqual(r,cash1033(c))
        self.assertEqual(r.initial_cash,c.initial_cash)
        self.assertEqual(r.final_cash,c.final_cash)
