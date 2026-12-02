from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.detector_event_validation639 import cohort642,exposure646,Exposure646
from test_detector_event641 import coverage_fixture641

class Exposure646Tests(unittest.TestCase):
    def test_complete_day_denominator_and_missing_day_attrition(self):
        e,p,l,w=coverage_fixture641()
        good=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(),windows=(w,))
        self.assertEqual(exposure646(good),Exposure646(1,1,Fraction(1)))
        bad=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(),windows=(replace(w,detector_complete=False),))
        self.assertEqual(exposure646(bad),Exposure646(1,0,None))
