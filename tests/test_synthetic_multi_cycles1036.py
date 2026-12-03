import unittest
from fractions import Fraction
from test_synthetic_multi_cycles1032 import chain1032
from swing_trading.synthetic_multi_cycles1029 import rates1036
from swing_trading.synthetic_multi_metrics1009 import rates1016


class ChainRates1036Tests(unittest.TestCase):
    def test_combined_counts_and_weighted_share_rates(self):
        c = chain1032()
        m = rates1036(c)
        local = tuple(rates1016(x.plan) for x in c.cycles)
        self.assertEqual(m.buy.executed_shares,sum(x.buy.executed_shares for x in local))
        self.assertEqual(m.sell.tracked_orders,sum(x.sell.tracked_orders for x in local))
        self.assertEqual(m.combined.share_fill_rate,Fraction(m.combined.executed_shares,m.combined.requested_shares))
