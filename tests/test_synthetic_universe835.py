from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Regime835,RegimeWitness835
from test_synthetic_temporal809 import day


def regime835(regime=Regime835.BULL,cutoff=1):
    return RegimeWitness835(day(cutoff),day(cutoff),regime,"synthetic-policy","market-snapshot")


class Regime835Tests(unittest.TestCase):
    def test_explicit_regime_never_lookahead(self):
        r = regime835()
        self.assertIs(r.regime,Regime835.BULL)
        self.assertIs(regime835(Regime835.UNKNOWN).regime,Regime835.UNKNOWN)
        for changes in ({"known_at":day(2)},{"regime":"BULL"},{"policy_version":""},{"snapshot_id":""}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
