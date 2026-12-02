from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_phase_validation649 import PhaseSetup649,PhaseObservation649,SyntheticPhase649
from test_detector_event639 import event639

def phase_fixture649():
    e=event639()
    b=e.private_witness.private_bar
    setup=PhaseSetup649(e.scope,"fixture-setup",b.market_bar_key)
    obs=PhaseObservation649(setup,"candidate-A",SyntheticPhase649.CANDIDATE,e.observed_utc,b)
    return e,obs

class PhaseEvidence649Tests(unittest.TestCase):
    def test_explicit_synthetic_phase_not_actionable(self):
        e,o=phase_fixture649()
        self.assertIsNone(o.first_actionable_utc)
        self.assertEqual(o.private_bar.market_bar_key,o.setup.origin_key)
        for changes in ({"synthetic_only":False},{"phase":"CONFIRMED"},{"observed_utc":o.private_bar.bar_end_utc-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(o,**changes)
        with self.assertRaises(ValueError):
            replace(o.setup,scope=replace(e.scope,exchange="HNX"))
