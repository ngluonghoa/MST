from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.detector_event_validation639 import events639
from test_cross_zone_replay630 import fixture630,run630

def event639():
    d,p,rows,keys=fixture630()
    return events639(run630(d,p,rows,keys))[0]

class EventIdentity639Tests(unittest.TestCase):
    def test_exact_causal_candidate_not_actionable(self):
        e=event639()
        self.assertEqual(e.scope.variant.zone_id,"B8")
        self.assertIsNone(e.first_actionable_utc)
        self.assertEqual(len(e.profile_sha),64)
        with self.assertRaises(ValueError):
            replace(e,observed_utc=e.private_witness.private_bar.market_bar_key.bar_start_utc-timedelta(seconds=1))
    def test_missing_cutoff_rejected(self):
        d,p,rows,keys=fixture630()
        with self.assertRaises(ValueError):
            events639(replace(run630(d,p,rows,keys),private_frames=()))
