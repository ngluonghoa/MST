import unittest
from dataclasses import replace
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import coverage1025,Regime1019


class RegimeCoverage1025Tests(unittest.TestCase):
    def test_explicit_unknown_preserves_all_quantities(self):
        s = study1021()
        rows = coverage1025(replace(s,observations=()))
        unknown = next(x for x in rows if x.regime is Regime1019.UNKNOWN)
        self.assertEqual(unknown.acquired_shares,1200)
        self.assertEqual(sum(x.acquired_shares for x in rows),1200)
        self.assertTrue(all(x.acquired_shares==x.realized_shares+x.remaining_shares for x in rows))
        self.assertTrue(all(x.acquired_shares==0 for x in rows if x.regime is not Regime1019.UNKNOWN))
