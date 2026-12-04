import unittest
from dataclasses import replace
from test_detector_phase651 import phase_plan651
from test_detector_phase652 import confirmed652
from swing_trading.detector_phase_validation649 import phase_inventory651
from swing_trading.synthetic_detector_archive1129 import phase1130


def phase_fixture1130():
    p,o,w = phase_plan651()
    return phase_inventory651(p,(o,confirmed652(o)),windows=(w,))


class Phase1130Tests(unittest.TestCase):
    def test_canonical_lifecycle_inventory(self):
        p = phase_fixture1130()
        self.assertEqual(phase1130(p),p)
        with self.assertRaisesRegex(ValueError,"REBUILT_PHASE_INVENTORY"):
            phase1130(replace(p,records=tuple(reversed(p.records))))
