"""§553 fictional first micro-high break and retained support proof."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b5_confirm553 import B5ConfirmPlan553, _validate553
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_support552 import fixture552, rf552
from test_b4_confirm541 import bar541
from test_s2_rally449 import alter


def fixture553(support=Timeframe.H1, frame=Timeframe.M15, *, failed=False, close=D(21), previous=D(17)):
    inputs,p=fixture552(support,failed=failed)
    held=inputs.snapshots_for(support)[p.target_index].selected
    rows=inputs.snapshots_for(frame)
    start=held.verified_at_utc+timedelta(minutes=1)
    cadence=timedelta(minutes=75 if frame is Timeframe.H1 else 20)
    shapes=((D(17),D(18)),(D(18),D(20)),(D(17),D(18)),
            (previous,max(D(18),previous)),(close,max(D(21),close)))
    extra=tuple(bar541(55300+i,frame,start+i*cadence,c,h,D(15))
                for i,(c,h) in enumerate(shapes))
    target=extra[-1].selected
    begin=p.history_start if frame is support else len(rows)
    stop=len(rows)+4 if frame is support else len(inputs.snapshots_for(support))
    inputs=alter(inputs,frame,rows+extra)
    return inputs,B5ConfirmPlan553(p,frame,begin,len(rows)+4,len(rows)-begin+1,
        B2PivotPolicy516(1,1,TiePolicy.STRICT_V1),stop,target.source_event_ids[0],
        target.observation_revision.source_revision_or_payload_digest,target.verified_at_utc)


class B5Confirm553Tests(unittest.TestCase):
    def test_frames_and_variants(self):
        for support in (Timeframe.H1,Timeframe.D1):
            for frame in (Timeframe.M15,Timeframe.H1):
                for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
                    for strategy in Strategy:
                        inputs,p=fixture553(support,frame,failed=failed)
                        r,s=rf552(inputs,p,variant,strategy)
                        self.assertIs(r.state,RangeState385.MATCH,r.reason)
                        self.assertEqual(r.private_pivot,D(20))
                        self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_first_cross_and_floor(self):
        for kw in (dict(close=D(20)),dict(previous=D(21)),dict(previous=D(14))):
            inputs,p=fixture553(**kw)
            self.assertIsNot(rf552(inputs,p)[0].state,RangeState385.MATCH)

    def test_exact_event_scope_and_support(self):
        inputs,p=fixture553()
        for q in (replace(p,event_id="wrong"),replace(p,event_id=p.prior.event_id),
                  replace(p,event_revision="wrong"),replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1)),
                  replace(p,prior=replace(p.prior,event_id="wrong"))):
            self.assertIs(rf552(inputs,q)[0].state,RangeState385.BLOCKED)
        self.assertIsNot(rf552(inputs,replace(p,support_stop=p.support_stop+1))[0].state,RangeState385.MATCH)

    def test_missing_and_invalid_config(self):
        inputs,p=fixture553()
        rows=inputs.snapshots_for(p.timeframe)
        self.assertIs(rf552(alter(inputs,p.timeframe,rows[:-1]),p)[0].state,RangeState385.MISSING)
        for q in (replace(p,prior=None),replace(p,timeframe=Timeframe.D1),replace(p,target_index=True),
                  replace(p,high_index=99),replace(p,support_stop=p.prior.target_index),
                  replace(p,event_revision=" "),replace(p,event_known_at_utc=p.event_known_at_utc.replace(tzinfo=None))):
            with self.assertRaises(ValueError):
                _validate553(q)
