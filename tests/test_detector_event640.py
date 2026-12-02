from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import LabelProtocol640,SyntheticLabel640
from test_detector_event639 import event639

def label_fixture640():
    e=event639()
    t=e.observed_utc
    p=LabelProtocol640("synthetic-v1",t-timedelta(hours=2),60,30,120)
    label=SyntheticLabel640("label-A",e.scope,t+timedelta(seconds=20),t+timedelta(seconds=140))
    return e,p,label

class LabelProtocol640Tests(unittest.TestCase):
    def test_known_and_horizon_both_required(self):
        e,p,label=label_fixture640()
        self.assertFalse(label.mature(p,label.target_utc))
        self.assertTrue(label.mature(p,label.known_utc))
        for n in (0,-1,True,31_536_001):
            with self.assertRaises(ValueError):
                replace(p,horizon_seconds=n)
        with self.assertRaises(ValueError):
            replace(label,known_utc=e.observed_utc)
