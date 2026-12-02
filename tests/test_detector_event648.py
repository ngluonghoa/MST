from dataclasses import replace
import unittest
from swing_trading.detector_event_validation639 import cohort642,report648
from test_detector_event641 import coverage_fixture641
from test_detector_event642 import cohort_fixture642

class EventReport648Tests(unittest.TestCase):
    def test_reproducible_exact_input_and_no_authority(self):
        r=report648(cohort_fixture642())
        self.assertEqual(r,report648(cohort_fixture642()))
        self.assertEqual(r["precision"],(1,1))
        self.assertEqual(r["lead_lag_microseconds"],(20_000_000,))
        self.assertEqual(r["decision"],"NO_TRADE")
        for k in ("source_released","oos_qualified","validation_qualified","production_qualified","publication_allowed"):
            self.assertIs(r[k],False)
        e,p,l,w=coverage_fixture641()
        changed=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(replace(l,label_id="other"),),windows=(w,))
        self.assertNotEqual(report648(changed)["input_sha256"],r["input_sha256"])
