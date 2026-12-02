from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import CoverageWindow641,coverage641
from test_detector_event640 import label_fixture640

def coverage_fixture641():
    e,p,label=label_fixture640()
    t=e.observed_utc
    w=CoverageWindow641(e.scope,"fictional-session-1",t-timedelta(minutes=10),t+timedelta(minutes=10),True,True)
    return e,p,label,w

class Coverage641Tests(unittest.TestCase):
    def test_missing_labels_not_covered_and_overlap_rejected(self):
        e,p,label,w=coverage_fixture641()
        self.assertTrue(w.covers(e.observed_utc,label.known_utc))
        self.assertFalse(replace(w,labels_complete=False).covers(e.observed_utc,label.known_utc))
        self.assertEqual(coverage641(e.scope,(w,)),(w,))
        for bad in ((w,w),(w,replace(w,symbol_day_id="2"))):
            with self.assertRaises(ValueError):
                coverage641(e.scope,bad)
        with self.assertRaises(ValueError):
            replace(w,detector_complete=1)
