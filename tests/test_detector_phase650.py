from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_phase_validation649 import PhaseInvalidation650
from test_detector_phase649 import phase_fixture649

class Invalidation650Tests(unittest.TestCase):
    def test_explicit_reason_and_causal_evidence_required(self):
        _,o=phase_fixture649()
        inv=PhaseInvalidation650(o.setup,"invalid-A",o.observed_utc+timedelta(seconds=10),o.private_bar,"fixture-breakdown")
        self.assertEqual(inv.setup,o.setup)
        for changes in ({"reason":""},{"synthetic_only":False},{"observed_utc":o.private_bar.bar_end_utc-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(inv,**changes)
