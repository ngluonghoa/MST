from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import cohort642,match643
from test_detector_event641 import coverage_fixture641
from test_detector_event642 import cohort_fixture642

class Match643Tests(unittest.TestCase):
    def test_unique_pair_and_ambiguous_label_not_greedy(self):
        self.assertEqual(match643(cohort_fixture642()).pairs,((0,0),))
        e,p,l,w=coverage_fixture641()
        for second in (replace(l,label_id="B"),replace(l,label_id="B",known_utc=w.end_utc+timedelta(seconds=1))):
            c=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(l,second),windows=(w,))
            m=match643(c)
            self.assertEqual(m.pairs,())
            self.assertEqual(m.unresolved_events,(0,))
            self.assertEqual(m.unresolved_labels,(0,1))
