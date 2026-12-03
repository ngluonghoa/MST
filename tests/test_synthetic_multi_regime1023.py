import unittest
from dataclasses import replace
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import tagged1023,at1022,Regime1019


class TaggedLots1023Tests(unittest.TestCase):
    def test_exact_lot_identity_and_causal_entry_label(self):
        s = study1021()
        tags = tagged1023(s)
        self.assertEqual(sum(x.lot.acquisition.shares for x in tags),1200)
        self.assertEqual(len({x.lot.key for x in tags}),len(tags))
        for t in tags:
            self.assertEqual(t.tag,at1022(s,t.lot.acquisition.known_utc))
        self.assertTrue(all(t.tag.regime is Regime1019.UNKNOWN
                            for t in tagged1023(replace(s,observations=()))))
