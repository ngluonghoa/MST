"""§519 fictional, closed, causal micro-pivot confirmation."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest
from unittest.mock import patch

from swing_trading.b2_confirm519 import B2ConfirmPlan519, _shape519
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_early518 import model518
from test_causal_indicators import make_bar,snap
from test_s2_rally449 import alter


def model519(tf=Timeframe.M15, *, close=D(17), pivot=D(16), k=D(0)):
    inputs,early = model518(k=k)
    rows = inputs.snapshots_for(tf)
    known = early.event_known_at_utc
    step = timedelta(minutes=20 if tf is Timeframe.M15 else 65)
    added = []
    for i,(h,c) in enumerate(((D(14),D(13)),(pivot,D(14)),(D(15),D(14)),(max(D(17),close),close))):
        start = known+step*(i+1)
        bar = make_bar(3500+i,timeframe=tf,start=start,open_price=D(12),high=h,low=D(11),close=c)
        if tf is Timeframe.H1:
            end = start+timedelta(hours=1)
            rev = replace(bar.observation_revision,first_known_time_utc=end,retrieved_at_utc=end+timedelta(minutes=1))
            bar = replace(bar,bar_end_utc=end,retrieved_at_utc=end+timedelta(minutes=1),
                          verified_at_utc=end+timedelta(minutes=2),observation_revision=rev)
        added.append(snap(bar))
    target = added[-1].selected
    plan = B2ConfirmPlan519(early,tf,len(rows),len(rows)+3,len(rows)+1,early.policy,15,
                           target.source_event_ids[0],target.observation_revision.source_revision_or_payload_digest,target.verified_at_utc)
    return alter(inputs,tf,rows+tuple(added)),plan


class B2Confirm519Tests(unittest.TestCase):
    def test_both_frames_and_strategies(self):
        for tf in (Timeframe.M15,Timeframe.H1):
            for strategy in Strategy:
                inputs,p = model519(tf)
                row,safe = run(inputs,p,strategy)
                route,proof = row.private_preview.assessments[-1]
                self.assertIs(route.selected_frame,tf)
                self.assertIs(proof.state,S1State439.MATCH)
                self.assertEqual(proof.private_pivot,D(16))
                self.assertEqual(proof.private_confirmation,D(17))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertEqual(safe["status"],"UNVERIFIED")

    def test_closed_cross_and_latest_pivot(self):
        for kw in (dict(close=D(16)),dict(pivot=D(15))):
            inputs,p = model519(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.NONMATCH)

    def test_prior_and_missing_target(self):
        inputs,p = model519(k=None)
        self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        inputs,p = model519()
        rows = inputs.snapshots_for(p.timeframe)
        self.assertIs(run(alter(inputs,p.timeframe,rows[:-1]),p)[0].private_preview.assessments[-1][1].state,S1State439.MISSING)

    def test_exact_identity_and_no_skipped_history(self):
        inputs,p = model519()
        for bad in (replace(p,event_id="bad"),replace(p,event_revision="bad"),
                    replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1))):
            self.assertIs(run(inputs,bad)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        bad = replace(p,history_start=p.history_start+1,pivot_index=p.pivot_index+1)
        self.assertIsNone(run(inputs,bad)[0].private_preview)

    def test_d1_gate_and_path_block(self):
        inputs,p = model519()
        for name,value,expected in (("_trend519",S1State439.NONMATCH,S1State439.NONMATCH),
                                    ("_trend519",S1State439.MISSING,S1State439.MISSING),
                                    ("_path519",None,S1State439.BLOCKED)):
            with patch("swing_trading.b2_confirm519."+name,return_value=value):
                self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,expected)
        bad = replace(p,d1_stop=16)
        self.assertIs(run(inputs,bad)[0].private_preview.assessments[-1][1].state,S1State439.MISSING)

    def test_support_breach(self):
        inputs,p = model519()
        rows = inputs.snapshots_for(p.timeframe)
        bars = list(r.selected for r in rows[p.history_start:p.target_index])
        prior = run(inputs,p.prior)[0].private_preview.assessments[-1][1]
        target = rows[p.target_index].selected
        bars[0] = replace(bars[0],low=D(8))
        self.assertIs(_shape519(p,prior,bars,target,D(16)).state,S1State439.NONMATCH)

    def test_invalid_plans(self):
        inputs,p = model519()
        for bad in (replace(p,prior=None),replace(p,timeframe=Timeframe.D1),replace(p,target_index=True),
                    replace(p,history_start=p.pivot_index),replace(p,pivot_index=p.target_index),
                    replace(p,d1_stop=14),replace(p,event_id=""),replace(p,event_known_at_utc=None)):
            self.assertIsNone(run(inputs,bad)[0].private_preview)
