from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_phase_validation649 import phase_inventory651,phase_history652,phase_times653
from test_detector_phase651 import phase_plan651
from test_detector_phase652 import confirmed652

class PhaseTimes653Tests(unittest.TestCase):
    def test_first_observed_not_source_time_or_repeated_warning(self):
        p,o,w=phase_plan651()
        repeat=replace(o,event_id="repeat-A",observed_utc=o.observed_utc+timedelta(seconds=1))
        c=confirmed652(o)
        h=phase_history652(phase_inventory651(p,(c,repeat,o),windows=(w,)))[0]
        t=phase_times653(h)
        self.assertEqual(t.candidate_utc,o.observed_utc)
        self.assertIsNone(t.early_utc)
        self.assertEqual(t.confirmed_utc,c.observed_utc)
        self.assertIsNone(t.invalidated_utc)
