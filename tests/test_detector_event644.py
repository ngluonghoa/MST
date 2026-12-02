from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import cohort642,counts644,EventCounts644
from test_detector_event641 import coverage_fixture641

class EventCounts644Tests(unittest.TestCase):
    def test_unmatched_and_unresolved_are_distinct(self):
        e,p,l,w=coverage_fixture641()
        late=replace(l,target_utc=l.target_utc+timedelta(seconds=100),known_utc=l.known_utc+timedelta(seconds=100))
        for windows,expected in (((w,),EventCounts644(0,1,1,0,0)),((),EventCounts644(0,0,0,1,1))):
            c=cohort642(e.scope,p,w.end_utc,events=(e,),labels=(late,),windows=windows)
            self.assertEqual(counts644(c),expected)
