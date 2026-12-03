import unittest
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import cohorts1024,Regime1019
from swing_trading.synthetic_multi_metrics1009 import outcomes1009


class RegimeCohorts1024Tests(unittest.TestCase):
    def test_exact_disjoint_partition_including_empty_and_unknown(self):
        s = study1021()
        c = cohorts1024(s)
        self.assertEqual(tuple(x.regime for x in c),tuple(Regime1019))
        self.assertCountEqual([l.key for x in c for l in x.lots],
                              [l.key for b in outcomes1009(s.plan) for l in b.lots])
        self.assertCountEqual([a for x in c for a in x.allocations],
                              [a for b in outcomes1009(s.plan) for a in b.allocations])
