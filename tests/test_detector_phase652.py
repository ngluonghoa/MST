from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_phase_validation649 import SyntheticPhase649,PhaseInvalidation650,phase_inventory651,phase_history652
from test_detector_phase651 import phase_plan651

def confirmed652(o, seconds=30):
    return replace(o,event_id="confirmed-A",phase=SyntheticPhase649.CONFIRMED,observed_utc=o.observed_utc+timedelta(seconds=seconds))

class PhaseHistory652Tests(unittest.TestCase):
    def test_skip_warning_without_backfill_and_terminal_invalidation(self):
        p,o,w=phase_plan651()
        c=confirmed652(o)
        h=phase_history652(phase_inventory651(p,(c,),windows=(w,)))[0]
        self.assertEqual(h.observations,(c,))
        i=PhaseInvalidation650(o.setup,"invalid-A",o.observed_utc+timedelta(seconds=10),o.private_bar,"fixture")
        with self.assertRaises(ValueError):
            phase_history652(phase_inventory651(p,(o,i,c),windows=(w,)))
        with self.assertRaises(ValueError):
            phase_history652(phase_inventory651(p,(o,replace(c,observed_utc=o.observed_utc)),windows=(w,)))
        with self.assertRaises(ValueError):
            phase_history652(phase_inventory651(p,(c,replace(o,observed_utc=c.observed_utc+timedelta(seconds=1))),windows=(w,)))
