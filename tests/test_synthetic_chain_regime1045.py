import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import holding1045
from swing_trading.synthetic_multi_cycles1029 import rates1036
from swing_trading.synthetic_multi_regime1019 import Regime1019


class ChainHolding1045Tests(unittest.TestCase):
    def test_share_weighted_holding_and_empty_cohort(self):
        s = chain_study1039()
        rows = holding1045(s)
        self.assertEqual(sum(r.duration.realized_shares for r in rows),rates1036(s.chain).sell.executed_shares)
        self.assertEqual(sum(r.duration.remaining_shares for r in rows),0)
        self.assertIsNone(next(r.duration.weighted_mean_seconds for r in rows if r.regime is Regime1019.UNKNOWN))
