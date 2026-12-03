import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import sensitivity1047
from swing_trading.synthetic_multi_regime1019 import Regime1019


class ChainSensitivity1047Tests(unittest.TestCase):
    def test_omission_exposes_zero_support_without_fabricated_expectancy(self):
        s = chain_study1039()
        rows = {(r.omitted_cycle,r.regime):r for r in sensitivity1047(s)}
        self.assertEqual(rows[0,Regime1019.BULL].remaining_lots,0)
        self.assertIsNone(rows[0,Regime1019.BULL].expectancy_net_r)
        self.assertGreater(rows[1,Regime1019.BULL].remaining_lots,0)
        self.assertIsNotNone(rows[1,Regime1019.BULL].expectancy_net_r)
