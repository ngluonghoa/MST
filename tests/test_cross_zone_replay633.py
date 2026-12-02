"""§633 retain observed trigger disappearance without inferring invalidation; fixture-only."""
from dataclasses import replace
import unittest
from swing_trading.cross_zone_validation630 import trigger_changes633
from test_cross_zone_replay630 import fixture630, run630

class TriggerChange633Tests(unittest.TestCase):
    def test_missing_frame_does_not_retroactively_delete_first_detection(self):
        d,p,rows,keys=fixture630()
        r=run630(d,p,rows,keys)
        a,b=r.private_frames
        self.assertEqual(len(trigger_changes633(r)),1)
        denied=replace(b,private_inputs=None,private_preview=None,reason="INPUT_DENIED_UNVERIFIED")
        changes=trigger_changes633(replace(r,private_frames=(a,denied)))
        self.assertEqual(tuple(c.state for c in changes),("OBSERVED_CANDIDATE","NO_LONGER_OBSERVED_UNVERIFIED"))
        self.assertEqual(changes[1].observed_at_utc,b.cutoff_utc)
        self.assertEqual(changes[0].private_witness,changes[1].private_witness)
