import unittest
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_metrics1009 import quality1013,closed1011


class MultiQuality1013Tests(unittest.TestCase):
    def test_pool_r_and_pnl_not_average_of_ratios(self):
        p = multi_cash979()
        lots = closed1011(p)
        q = quality1013(p)
        self.assertEqual(q.closed_count,len(lots))
        self.assertEqual(q.expectancy_net_r,sum((x.net_r for x in lots),Fraction(0))/len(lots))
        self.assertEqual(q.gross_positive_net_pnl,sum((x.net_pnl for x in lots if x.net_pnl>0),Fraction(0)))
        losses = sum((-x.net_pnl for x in lots if x.net_pnl<0),Fraction(0))
        self.assertEqual(q.profit_factor,q.gross_positive_net_pnl/losses if losses else None)
