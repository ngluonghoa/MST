from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import CoverageWindow641
from swing_trading.detector_phase_validation649 import PhasePlan651,phase_inventory651
from test_detector_phase649 import phase_fixture649

def phase_plan651():
    e,o=phase_fixture649()
    t=o.observed_utc
    p=PhasePlan651(o.setup.scope,e.code_sha,e.profile_sha,t-timedelta(minutes=20),t+timedelta(minutes=10),120)
    w=CoverageWindow641(o.setup.scope,"fixture-day",t-timedelta(minutes=10),p.as_of,True,True)
    return p,o,w

class PhaseInventory651Tests(unittest.TestCase):
    def test_exact_scope_clock_and_immutable_ids(self):
        p,o,w=phase_plan651()
        self.assertEqual(phase_inventory651(p,(o,),windows=(w,)).records,(o,))
        for records in ((o,o),(replace(o,observed_utc=p.as_of+timedelta(seconds=1)),)):
            with self.assertRaises(ValueError):
                phase_inventory651(p,records,windows=(w,))
        with self.assertRaises(ValueError):
            phase_inventory651(p,(o,),windows=(replace(w,end_utc=p.as_of+timedelta(seconds=1)),))
        with self.assertRaises(ValueError):
            replace(p,profile_sha="not-a-digest")
