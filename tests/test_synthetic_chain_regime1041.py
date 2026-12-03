import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import tagged1041
from swing_trading.synthetic_multi_regime1019 import Regime1019


class ChainTags1041Tests(unittest.TestCase):
    def test_cycle_scoped_tags_and_unique_actual_acquisition_lots(self):
        s = chain_study1039()
        rows = tagged1041(s)
        self.assertTrue(rows)
        self.assertEqual(len({r.tagged.lot.key for r in rows}),len(rows))
        self.assertEqual({(r.cycle_index,r.tagged.tag.regime) for r in rows},
                         {(0,Regime1019.BULL),(1,Regime1019.BEAR)})
