"""§636 record conflict observations without converting resolution into a trade; fixture-only."""
from dataclasses import replace
import unittest
from swing_trading.candidate_events591 import CandidateConflict595
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from swing_trading.cross_zone_validation630 import conflict_changes636
from test_cross_zone_replay630 import fixture630, run630

class ConflictReplay636Tests(unittest.TestCase):
    def test_conflict_and_disappearance_are_not_trade_labels(self):
        d,p,rows,keys=fixture630()
        r=run630(d,p,rows,keys)
        a,b=r.private_frames
        # Synthetic relation only; not an independently evaluated sell fixture.
        k=next(e.private_variant.key for e in a.private_preview.private_evidence if e.complete)
        conflict=CandidateConflict595(k,VariantKey589("S6",Strategy.SHORT,"S6/BASE"),"SAME_FRAME_CONFLICT_NO_TRADE")
        first=replace(a,private_preview=replace(a.private_preview,private_conflicts=(conflict,)))
        changes=conflict_changes636(replace(r,private_frames=(first,b)))
        self.assertEqual(tuple(x.state for x in changes),("SAME_FRAME_CONFLICT_NO_TRADE","NO_LONGER_OBSERVED_UNVERIFIED"))
        self.assertTrue(all(x.private_conflict.decision=="NO_TRADE" for x in changes))
        self.assertEqual(conflict_changes636(r),())
