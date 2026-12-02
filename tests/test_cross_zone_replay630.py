"""§630 chronological cross-zone replay uses the exact shared variant engine."""
from datetime import timedelta
import unittest
from swing_trading.b8_causal_execution579 import B8StrictPlan588
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375
from swing_trading.position_risk596 import evaluate_cross_zone598
from swing_trading.unified_mode459 import EngineMode
from swing_trading.cross_zone_validation630 import replay_cross_zone630
from test_b8_portfolio587 import fixture587
from test_unified_mode459 import profile
from test_validation_replay461 import schedule
from test_causal_indicators import make_bar


def fixture630():
    d,p,v=fixture587()
    req=BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p))
    rows=tuple(s.selected for _,bucket in d.buckets for s in bucket if s.selected is not None)
    keys=tuple(s.market_bar_key for _,bucket in d.buckets for s in bucket)
    plan=schedule((d.as_of_utc,d.as_of_utc+timedelta(seconds=1)),profile((req,)))
    return d,plan,rows,keys


def run630(d,plan,rows,keys):
    return replay_cross_zone630(plan,instrument_id=d.instrument_id,exchange=d.exchange,
                                m5_armed=d.m5_armed,market_bar_keys=keys,source_rows=rows)


class CrossZoneReplay630Tests(unittest.TestCase):
    def test_shared_engine_per_causal_cutoff(self):
        d,plan,rows,keys=fixture630()
        r=run630(d,plan,rows,keys)
        self.assertFalse(r.action_eligible)
        for frame in r.private_frames:
            self.assertIsNotNone(frame.private_inputs)
            self.assertEqual(frame.private_inputs.as_of_utc,frame.cutoff_utc)
            self.assertEqual(frame.private_preview,evaluate_cross_zone598(frame.private_inputs,
                             mode=EngineMode.VALIDATION,profile=plan.profile))
            self.assertFalse(frame.private_preview.action_eligible)
        self.assertTrue(any(e.complete for e in r.private_frames[0].private_preview.private_evidence))

    def test_unverified_rows_are_not_backdated(self):
        row=make_bar(0)
        k=row.market_bar_key
        plan=schedule((row.observation_revision.first_known_time_utc,row.verified_at_utc),profile(()))
        r=replay_cross_zone630(plan,instrument_id=k.instrument_id,exchange=k.exchange,m5_armed=False,
                               market_bar_keys=(k,),source_rows=(row,))
        self.assertIsNone(r.private_frames[0].private_preview)
        self.assertEqual(r.private_frames[0].reason,"INPUT_DENIED_UNVERIFIED")
        self.assertIsNotNone(r.private_frames[1].private_preview)
