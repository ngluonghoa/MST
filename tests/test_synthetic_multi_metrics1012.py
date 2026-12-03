import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_metrics1009 import distribution1012,closed1011


class MultiDistribution1012Tests(unittest.TestCase):
    def test_counts_derive_from_closed_lots_not_symbol_means(self):
        p = multi_cash979()
        lots = closed1011(p)
        d = distribution1012(p)
        self.assertEqual(d.count,len(lots))
        self.assertEqual((d.wins,d.losses,d.flats),(sum(x.net_pnl>0 for x in lots),
                         sum(x.net_pnl<0 for x in lots),sum(x.net_pnl==0 for x in lots)))
