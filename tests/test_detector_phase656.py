from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_phase_validation649 import SyntheticPhase649,phase_inventory651,warning_latencies656
from test_detector_phase651 import phase_plan651
from test_detector_phase652 import confirmed652

class PhaseLatency656Tests(unittest.TestCase):
    def test_latency_separate_for_early_and_candidate(self):
        p,o,w=phase_plan651()
        early=replace(o,event_id="early-A",phase=SyntheticPhase649.EARLY,observed_utc=o.observed_utc+timedelta(seconds=10))
        c=confirmed652(o)
        inv=phase_inventory651(p,(c,early,o),windows=(w,))
        self.assertEqual(warning_latencies656(inv,SyntheticPhase649.CANDIDATE),(timedelta(seconds=30),))
        self.assertEqual(warning_latencies656(inv,SyntheticPhase649.EARLY),(timedelta(seconds=20),))
        self.assertEqual(warning_latencies656(phase_inventory651(p,(o,c),windows=()),SyntheticPhase649.CANDIDATE),())
