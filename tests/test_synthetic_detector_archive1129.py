import unittest
from dataclasses import replace
from test_detector_event642 import cohort_fixture642
from swing_trading.synthetic_detector_archive1129 import cohort1129


class Cohort1129Tests(unittest.TestCase):
    def test_rebuild_and_reject_forged_scoring_indices(self):
        c = cohort_fixture642()
        self.assertEqual(cohort1129(c),c)
        with self.assertRaisesRegex(ValueError,"REBUILT_SCORABLE_INVENTORY"):
            cohort1129(replace(c,scorable_events=()))
