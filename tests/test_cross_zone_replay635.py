"""§635 retain primary selection changes at observed cutoffs including unresolved states; fixture-only."""
from dataclasses import replace
import unittest
from swing_trading.cross_zone_validation630 import selection_changes635
from test_cross_zone_replay630 import fixture630, run630

class SelectionReplay635Tests(unittest.TestCase):
    def test_primary_and_loss_of_evidence_remain_separate(self):
        d,p,rows,keys=fixture630()
        r=run630(d,p,rows,keys)
        a,b=r.private_frames
        changes=selection_changes635(r)
        self.assertEqual(len(changes),1)
        self.assertIsNotNone(changes[0].private_selection.primary)
        altered=replace(changes[0].private_selection,primary=None,secondary=(),reason="PRIMARY_UNRESOLVED")
        next_frame=replace(b,private_preview=replace(b.private_preview,private_selections=(altered,)))
        changes=selection_changes635(replace(r,private_frames=(a,next_frame)))
        self.assertEqual(tuple(c.state for c in changes),("EXACT_TRIGGER_SPECIFICITY_CANDIDATE","NO_LONGER_OBSERVED_UNVERIFIED","PRIMARY_UNRESOLVED"))
        self.assertIsNone(changes[-1].private_selection.primary)
