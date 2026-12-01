"""§552 fictional later B5 support hold, no signal or action authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b5_support552 import B5SupportPlan552, _validate552
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_early551 import fixture551
from test_b5_retest550 import evaluate550
from test_b4_confirm541 import bar541
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture552(frame=Timeframe.H1, *, failed=False, close=D(16), previous=D(16)):
    inputs,p = fixture551(failed=failed)
    early = inputs.snapshots_for(Timeframe.M15)[p.target_index].selected
    rows = inputs.snapshots_for(frame)
    start = early.verified_at_utc+timedelta(minutes=1)
    cadence = timedelta(days=1) if frame is Timeframe.D1 else timedelta(minutes=75)
    path = tuple(bar541(55200+i, frame, start+i*cadence, c, D(18), D(15))
                 for i,c in enumerate((previous,close)))
    target = path[-1].selected
    inputs = alter(inputs,frame,rows+path)
    return inputs,B5SupportPlan552(p,frame,len(rows),len(rows)+1,target.source_event_ids[0],
        target.observation_revision.source_revision_or_payload_digest,target.verified_at_utc)


def rf552(inputs,p,variant="B5/E_RECLAIM",strategy=Strategy.SHORT):
    a,safe=evaluate550(inputs,p,variant,strategy)
    return a[-1][1],safe


class B5Support552Tests(unittest.TestCase):
    def test_frames_variants_strategies(self):
        for frame in (Timeframe.H1,Timeframe.D1):
            for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
                for strategy in Strategy:
                    inputs,p=fixture552(frame,failed=failed)
                    r,s=rf552(inputs,p,variant,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_pivot,D(15))
                    self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_exact_closed_hold_and_intervening_loss(self):
        for kw,state in ((dict(close=D(15)),RangeState385.MATCH),
                         (dict(close=D(14)),RangeState385.NONMATCH),
                         (dict(previous=D(14)),RangeState385.NONMATCH)):
            inputs,p=fixture552(**kw)
            self.assertIs(rf552(inputs,p)[0].state,state)

    def test_event_clock_and_no_skipped_path(self):
        inputs,p=fixture552()
        for q in (replace(p,event_id="wrong"),replace(p,event_id=p.prior.event_id),
                  replace(p,event_revision="wrong"),replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1)),
                  replace(p,history_start=p.target_index)):
            self.assertIs(rf552(inputs,q)[0].state,RangeState385.BLOCKED)

    def test_missing_late_and_prior(self):
        inputs,p=fixture552()
        rows=inputs.snapshots_for(p.timeframe)
        self.assertIs(rf552(alter(inputs,p.timeframe,rows[:-1]),p)[0].state,RangeState385.MISSING)
        late=snap(replace(rows[-2].selected,verified_at_utc=rows[-1].market_bar_key.bar_start_utc+timedelta(seconds=1)))
        self.assertIs(rf552(alter(inputs,p.timeframe,rows[:-2]+(late,rows[-1])),p)[0].state,RangeState385.BLOCKED)
        self.assertIs(rf552(inputs,replace(p,prior=replace(p.prior,candidate_epsilon=None)))[0].state,RangeState385.BLOCKED)

    def test_bad_config(self):
        inputs,p=fixture552()
        for q in (replace(p,prior=None),replace(p,timeframe=Timeframe.M15),
                  replace(p,target_index=True),replace(p,history_start=p.target_index+1),
                  replace(p,event_id=" "),replace(p,event_known_at_utc=p.event_known_at_utc.replace(tzinfo=None))):
            with self.assertRaises(ValueError):
                _validate552(q)
