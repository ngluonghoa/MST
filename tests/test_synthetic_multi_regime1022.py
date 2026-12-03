import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import at1022,Regime1019


class RegimeAsOf1022Tests(unittest.TestCase):
    def test_boundary_half_open_and_uncovered_not_fabricated(self):
        s = study1021()
        a,b = s.observations
        self.assertEqual(at1022(s,a.start).regime,Regime1019.BULL)
        self.assertEqual(at1022(s,b.start).regime,Regime1019.BEAR)
        missing = at1022(replace(s,observations=(a,)),b.start)
        self.assertEqual(missing.regime,Regime1019.UNKNOWN)
        self.assertIsNone(missing.evidence_id)
        with self.assertRaises(ValueError):
            at1022(s,a.start-timedelta(seconds=1))
