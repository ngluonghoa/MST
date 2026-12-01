"""§551 fictional closed M15 variant proof and fail-closed boundaries."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b5_early551 import B5EarlyPlan551, _validate551
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_retest550 import fixture550, evaluate550
from test_causal_indicators import make_bar, snap
from test_s2_rally449 import alter


def fixture551(tf=Timeframe.H1, *, failed=False, epsilon=D(0)):
    inputs,p = fixture550(tf,low=D(14),close=D(14)) if failed else fixture550(tf)
    rows = inputs.snapshots_for(Timeframe.M15)
    if failed:
        extra = snap(make_bar(5510,timeframe=Timeframe.M15,
            start=rows[-1].selected.verified_at_utc+timedelta(minutes=20),
            open_price=D(14),high=D(17),low=D(14),close=D(16)))
        rows = rows+(extra,)
        inputs = alter(inputs,Timeframe.M15,rows)
    bar = rows[-1].selected
    return inputs,B5EarlyPlan551(p,len(rows)-1,0,len(inputs.snapshots_for(Timeframe.D1)),
        epsilon,bar.source_event_ids[0],bar.observation_revision.source_revision_or_payload_digest,
        bar.verified_at_utc,bar.verified_at_utc+timedelta(minutes=1))


class B5Early551Tests(unittest.TestCase):
    def test_separate_variants_frames_strategies(self):
        for tf in (Timeframe.H1,Timeframe.D1):
            for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
                for strategy in Strategy:
                    inputs,p=fixture551(tf,failed=failed)
                    a,safe=evaluate550(inputs,p,variant,strategy)
                    self.assertIs(a[-1][1].state,RangeState385.MATCH,a[-1][1].reason)
                    self.assertFalse(safe["phases"][2]["action_eligible"])

    def test_event_and_expiry_fail_closed(self):
        inputs,p=fixture551()
        for q in (replace(p,event_id="wrong"),replace(p,event_revision="wrong"),
                  replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1)),
                  replace(p,expires_at_utc=p.event_known_at_utc-timedelta(seconds=1))):
            self.assertIs(evaluate550(inputs,q)[0][-1][1].state,RangeState385.BLOCKED)

    def test_threshold_without_default_and_geometry(self):
        for epsilon,state in ((None,RangeState385.DISTANCE),(D(100),RangeState385.NONMATCH)):
            inputs,p=fixture551(epsilon=epsilon)
            self.assertIs(evaluate550(inputs,p)[0][-1][1].state,state)
        inputs,p=fixture551(failed=True)
        q=replace(p,target_index=p.prior.target_index)
        rows=inputs.snapshots_for(Timeframe.M15)
        b=rows[q.target_index].selected
        q=replace(q,event_id=b.source_event_ids[0],event_revision=b.observation_revision.source_revision_or_payload_digest,
                  event_known_at_utc=b.verified_at_utc)
        self.assertIs(evaluate550(inputs,q)[0][-1][1].state,RangeState385.NONMATCH)

    def test_missing_and_invalid_config(self):
        inputs,p=fixture551(failed=True)
        rows=inputs.snapshots_for(Timeframe.M15)
        self.assertIs(evaluate550(alter(inputs,Timeframe.M15,rows[:-1]),p,"B5/E_FAILED_BREAK")[0][-1][1].state,RangeState385.MISSING)
        for q in (replace(p,prior=None),replace(p,target_index=True),replace(p,target_index=p.target_index+1),
                  replace(p,atr_start=p.atr_stop-1),replace(p,candidate_epsilon=D(-1)),
                  replace(p,event_revision=" "),replace(p,expires_at_utc=p.expires_at_utc.replace(tzinfo=None))):
            with self.assertRaises(ValueError):
                _validate551(q,"B5/E_FAILED_BREAK")
