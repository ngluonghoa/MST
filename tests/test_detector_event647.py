from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import cohort642,lead_times647
from test_detector_event641 import coverage_fixture641
from test_detector_event642 import cohort_fixture642

class LeadTime647Tests(unittest.TestCase):
    def test_signed_lead_and_lag_not_source_bar_time(self):
        self.assertEqual(lead_times647(cohort_fixture642()),(timedelta(seconds=20),))
        e,p,l,w=coverage_fixture641()
        lag=replace(l,target_utc=e.observed_utc-timedelta(seconds=10))
        c=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(lag,),windows=(w,))
        self.assertEqual(lead_times647(c),(timedelta(seconds=-10),))
        missing=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(l,),windows=())
        self.assertEqual(lead_times647(missing),())
