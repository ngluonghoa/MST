from dataclasses import replace
import unittest
from swing_trading.detector_phase_validation649 import phase_inventory651,phase_report658
from test_detector_phase651 import phase_plan651
from test_detector_phase652 import confirmed652

class PhaseReport658Tests(unittest.TestCase):
    def test_reproducible_distinct_warning_denominator_and_no_authority(self):
        p,o,w=phase_plan651()
        c=confirmed652(o)
        a=phase_report658(phase_inventory651(p,(o,c),windows=(w,)))
        b=phase_report658(phase_inventory651(p,(c,o),windows=(w,)))
        self.assertEqual(a,b)
        self.assertEqual(a["candidate"]["rate"],(1,1))
        self.assertIsNone(a["early"]["rate"])
        self.assertEqual(a["decision"],"NO_TRADE")
        for k in ("source_released","validation_qualified","oos_qualified","production_qualified","publication_allowed"):
            self.assertIs(a[k],False)
        changed=phase_report658(phase_inventory651(replace(p,horizon_seconds=1),(c,o),windows=(w,)))
        self.assertNotEqual(a["input_sha256"],changed["input_sha256"])
        self.assertEqual(changed["candidate"]["rate"],(0,1))
