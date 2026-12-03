import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import support1043
from swing_trading.synthetic_multi_regime1019 import Regime1019


class ChainSupport1043Tests(unittest.TestCase):
    def test_cycle_support_not_lot_count_and_unknown_retained(self):
        rows = {r.coverage.regime:r for r in support1043(chain_study1039())}
        self.assertEqual(rows[Regime1019.BULL].supporting_cycles,1)
        self.assertEqual(rows[Regime1019.BEAR].supporting_cycles,1)
        self.assertGreater(rows[Regime1019.BULL].coverage.acquisition_lots,1)
        self.assertEqual(rows[Regime1019.UNKNOWN].supporting_cycles,0)
