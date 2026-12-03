from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Regime835,regime_metrics837
from test_synthetic_universe836 import slice836
from test_synthetic_universe835 import regime835


class RegimeMetrics837Tests(unittest.TestCase):
    def test_denominators_and_explicit_unknown(self):
        s = slice836()
        rows = regime_metrics837((s,))
        self.assertEqual((rows[0].requested,rows[0].eligible,rows[0].observed,rows[0].mean_net_r),(3,1,1,1))
        self.assertIsNone(rows[1].mean_net_r)
        missing = regime_metrics837((replace(s,outcomes=()),))[0]
        self.assertEqual(missing.missing_outcomes,1)
        self.assertIsNone(missing.mean_net_r)
        unknown = regime_metrics837((replace(s,regime=regime835(Regime835.UNKNOWN)),))[-1]
        self.assertEqual(unknown.observed,1)
        for bad in ((),(s,s),(None,)):
            with self.assertRaises(ValueError):
                regime_metrics837(bad)
