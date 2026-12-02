"""§632 record first observed exact RF witness per variant across replay frames; fixture-only."""
import unittest
from swing_trading.cross_zone_validation630 import trigger_history632
from test_cross_zone_replay630 import fixture630, run630

class TriggerReplay632Tests(unittest.TestCase):
    def test_repeated_witness_counted_once_at_first_cutoff(self):
        d,p,rows,keys=fixture630()
        r=run630(d,p,rows,keys)
        history=trigger_history632(r)
        self.assertEqual(len(history),1)
        w=history[0]
        self.assertEqual(w.first_observed_utc,p.scoring_cutoffs_utc[0])
        self.assertLessEqual(w.private_witness.private_bar.verified_at_utc,w.first_observed_utc)
        self.assertEqual(w.private_witness.key.zone_id,"B8")
