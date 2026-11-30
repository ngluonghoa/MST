"""§540 fictional closed first-HL reclaim and causal identity."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b4_early540 import B4EarlyPlan540
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_pullback539 import fixture as pullback_fixture
from test_b4_transition538 import evaluate
from test_causal_indicators import make_bar,snap
from test_s2_rally449 import alter


def fixture540(tf=Timeframe.H1,*,close=D(24),low=D(19),k=D(0),extra=False):
    inputs,p=pullback_fixture(tf)
    rows=inputs.snapshots_for(Timeframe.M15)
    start=rows[-1].market_bar_key.bar_start_utc
    added=[]
    for i in range(2 if extra else 1):
        begin=start+timedelta(minutes=20*(i+1))
        added.append(snap(make_bar(5410+i,timeframe=Timeframe.M15,start=begin,
            high=max(D(25),close),low=min(low,close),close=close,open_price=close)))
    target=added[-1].selected
    inputs=alter(inputs,Timeframe.M15,rows+tuple(added))
    daily=inputs.snapshots_for(Timeframe.D1)
    return inputs,B4EarlyPlan540(p,len(rows)+len(added)-1,0,len(daily),k,
        target.source_event_ids[0],target.observation_revision.source_revision_or_payload_digest,target.verified_at_utc)


def re540(inputs,p,strategy=Strategy.SHORT):
    r,s=evaluate(inputs,p,strategy)
    return r.private_preview.assessments[-1][1],s


class B4Early540Tests(unittest.TestCase):
    def test_both_transition_frames_strategies_and_redaction(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            for strategy in Strategy:
                inputs,p=fixture540(tf)
                r,s=re540(inputs,p,strategy)
                self.assertIs(r.state,RangeState385.MATCH)
                self.assertEqual(r.private_hl,D(18))
                self.assertEqual(r.private_reclaim,D(22))
                self.assertEqual(s['status'],'UNVERIFIED')
                self.assertFalse(s['phases'][2]['action_eligible'])
                self.assertNotIn(p.event_id,json.dumps(s))

    def test_threshold_and_first_reclaim(self):
        for kw,state in ((dict(k=None),RangeState385.DISTANCE),(dict(k=D(100)),RangeState385.NONMATCH),
                         (dict(close=D(22)),RangeState385.NONMATCH),(dict(low=D(17)),RangeState385.NONMATCH),
                         (dict(extra=True),RangeState385.NONMATCH)):
            inputs,p=fixture540(**kw)
            self.assertIs(re540(inputs,p)[0].state,state)

    def test_identity_and_clock(self):
        inputs,p=fixture540()
        for bad in (replace(p,event_id='wrong'),replace(p,event_id=p.prior.context.event_id),
                    replace(p,event_revision='wrong'),replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1))):
            self.assertIs(re540(inputs,bad)[0].state,RangeState385.BLOCKED)

    def test_missing_and_late_bar(self):
        inputs,p=fixture540()
        rows=inputs.snapshots_for(Timeframe.M15)
        self.assertIs(re540(alter(inputs,Timeframe.M15,rows[:-1]),p)[0].state,RangeState385.MISSING)
        i=p.target_index-1
        late=snap(replace(rows[i].selected,verified_at_utc=rows[-1].market_bar_key.bar_start_utc+timedelta(seconds=1)))
        self.assertIs(re540(alter(inputs,Timeframe.M15,rows[:i]+(late,)+rows[i+1:]),p)[0].state,RangeState385.BLOCKED)

    def test_invalid_plan(self):
        inputs,p=fixture540()
        for bad in (replace(p,target_index=True),replace(p,candidate_epsilon=D(-1)),replace(p,prior=None)):
            _,s=evaluate(inputs,bad)
            self.assertTrue(all(x['ingredient_state']=='CONFIG_REJECTED' for x in s['phases']))
