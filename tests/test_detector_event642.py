from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import cohort642
from test_detector_event641 import coverage_fixture641

def cohort_fixture642():
    e,p,l,w=coverage_fixture641()
    return cohort642(e.scope,p,w.end_utc,events=(e,),labels=(l,),windows=(w,))

class Cohort642Tests(unittest.TestCase):
    def test_missing_coverage_and_unmatured_label(self):
        e,p,l,w=coverage_fixture641()
        good=cohort_fixture642()
        self.assertEqual((good.scorable_events,good.scorable_labels),((0,),(0,)))
        for windows in ((),(replace(w,labels_complete=False),)):
            bad=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(l,),windows=windows)
            self.assertEqual((bad.scorable_events,bad.scorable_labels),((),()))
        late=replace(l,known_utc=w.end_utc+timedelta(seconds=1))
        bad=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(late,),windows=(w,))
        self.assertEqual(bad.scorable_labels,())
    def test_duplicate_events_and_labels_rejected(self):
        e,p,l,w=coverage_fixture641()
        for ev,la in (((e,e),(l,)),((e,),(l,l))):
            with self.assertRaises(ValueError):
                cohort642(e.scope,p,w.end_utc,events=ev,labels=la,windows=(w,))
