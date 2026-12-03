import unittest
from fractions import Fraction
from test_synthetic_multi_cycles1032 import chain1032
from swing_trading.synthetic_multi_cycles1029 import outcomes1034
from swing_trading.synthetic_multi_metrics1009 import closed1011


class ChainOutcomes1034Tests(unittest.TestCase):
    def test_pooled_closed_lot_expectancy(self):
        c = chain1032()
        lots = tuple(l for x in c.cycles for l in closed1011(x.plan))
        r = outcomes1034(c)
        self.assertEqual(r.distribution.count,len(lots))
        self.assertEqual(r.quality.expectancy_net_r,sum((l.net_r for l in lots),Fraction(0))/len(lots))
