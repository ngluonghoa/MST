import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import cohorts1042, tagged1041
from swing_trading.synthetic_multi_regime1019 import Regime1019


class ChainCohorts1042Tests(unittest.TestCase):
    def test_pool_exact_lots_and_preserve_empty_unknown_cohort(self):
        s = chain_study1039()
        rows = cohorts1042(s)
        self.assertEqual(tuple(r.regime for r in rows),tuple(Regime1019))
        self.assertEqual({l.key for r in rows for l in r.lots},
                         {r.tagged.lot.key for r in tagged1041(s)})
        self.assertFalse(rows[-1].lots)
