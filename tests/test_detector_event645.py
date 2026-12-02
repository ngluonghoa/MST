from fractions import Fraction
import unittest
from swing_trading.detector_event_validation639 import cohort642,precision_recall645
from test_detector_event641 import coverage_fixture641
from test_detector_event642 import cohort_fixture642

class PrecisionRecall645Tests(unittest.TestCase):
    def test_zero_denominator_is_unknown_not_zero(self):
        self.assertEqual(precision_recall645(cohort_fixture642()),(Fraction(1),Fraction(1)))
        e,p,l,w=coverage_fixture641()
        missing=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(l,),windows=())
        self.assertEqual(precision_recall645(missing),(None,None))
        no_alert=cohort642(e.scope,p,w.end_utc,events=(),labels=(l,),windows=(w,))
        self.assertEqual(precision_recall645(no_alert),(None,Fraction(0)))
