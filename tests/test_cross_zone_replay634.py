"""§634 preserve causal historical origin witnesses across replay cutoffs; fixture-only."""
from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.cross_zone_validation630 import origin_history634, CrossZoneFrame630, CrossZoneSequence630
from swing_trading.position_risk596 import evaluate_cross_zone598
from swing_trading.unified_mode459 import EngineMode
from test_candidate_origin591 import fixture591
from test_unified_mode459 import profile
from test_validation_replay461 import schedule

class OriginReplay634Tests(unittest.TestCase):
    def test_first_observation_not_backdated_to_origin_bar(self):
        d,e=fixture591("B5")
        req=e.private_variant.private_request
        p=schedule((d.as_of_utc,d.as_of_utc+timedelta(seconds=1)),profile((req,)))
        frames=[]
        for cutoff in p.scoring_cutoffs_utc:
            data=replace(d,as_of_utc=cutoff)
            frames.append(CrossZoneFrame630(cutoff,"CANDIDATE_ONLY_UNVERIFIED",data,
                          evaluate_cross_zone598(data,mode=EngineMode.VALIDATION,profile=p.profile)))
        r=CrossZoneSequence630(p,tuple(frames))
        history=origin_history634(r)
        self.assertEqual(len(history),1)
        self.assertEqual(history[0].first_observed_utc,d.as_of_utc)
        self.assertLess(history[0].private_origin.private_bar.verified_at_utc,d.as_of_utc)
        self.assertEqual(history[0].private_origin.kind,"BULLISH_BREAKOUT")
        self.assertEqual(origin_history634(replace(r,private_frames=())),())
