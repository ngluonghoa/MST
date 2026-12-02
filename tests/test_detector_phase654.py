from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_phase_validation649 import PhaseInvalidation650,SyntheticPhase649,PhaseOutcome654,phase_inventory651,conversions654
from test_detector_phase651 import phase_plan651
from test_detector_phase652 import confirmed652

class Conversion654Tests(unittest.TestCase):
    def test_outcome_uses_horizon_coverage_and_explicit_invalidation(self):
        p,o,w=phase_plan651()
        c=confirmed652(o)
        inv=PhaseInvalidation650(o.setup,"invalid-A",o.observed_utc+timedelta(seconds=10),o.private_bar,"fixture")
        for records,windows,expected in (((o,c),(w,),PhaseOutcome654.CONVERTED),((o,inv),(w,),PhaseOutcome654.INVALIDATED),((o,),(w,),PhaseOutcome654.EXPIRED),((o,c),(),PhaseOutcome654.UNRESOLVED),((c,),(w,),PhaseOutcome654.NO_WARNING)):
            r=conversions654(phase_inventory651(p,records,windows=windows),SyntheticPhase649.CANDIDATE)[0]
            self.assertIs(r.outcome,expected)
        short=replace(p,as_of=o.observed_utc+timedelta(seconds=5))
        r=conversions654(phase_inventory651(short,(o,),windows=()),SyntheticPhase649.CANDIDATE)[0]
        self.assertIs(r.outcome,PhaseOutcome654.CENSORED)
        with self.assertRaises(ValueError):
            conversions654(phase_inventory651(p,(o,),windows=(w,)),SyntheticPhase649.CONFIRMED)
