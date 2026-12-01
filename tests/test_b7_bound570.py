"""§570 fictional B7 event/revision and causal phase binding."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b7_bound570 import B7BoundPlan570, _validate570
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_support_preview409 import run
from test_b7_trend413 import setup


def fixture570(*,choch=False,tf=Timeframe.M15):
    data,g,v=setup(choch=choch,tf=tf)
    g=replace(g,candidate_k_near=D(2),trend=replace(g.trend,intermediate=()))
    rc=data.snapshots_for(Timeframe.M15)[g.target_index].selected
    a=data.snapshots_for(Timeframe.M15)[g.target_index+1].selected
    b=data.snapshots_for(tf)[g.rf.breakout_index].selected
    return data,B7BoundPlan570(g,"fictional-bound-policy",rc.market_bar_key.bar_start_utc,
        a.source_event_ids[0],a.observation_revision.source_revision_or_payload_digest,a.verified_at_utc,
        b.source_event_ids[0],b.observation_revision.source_revision_or_payload_digest,b.verified_at_utc),v


def rf570(data,p,v,strategy=Strategy.SHORT):
    row,safe=run(data,p,strategy=strategy,variant=v)
    return row.private_preview.assessments[-1][1],safe


class B7Bound570Tests(unittest.TestCase):
    def test_both_variants_frames_strategies(self):
        for choch in (False,True):
            for tf in (Timeframe.M15,Timeframe.H1):
                for strategy in Strategy:
                    data,p,v=fixture570(choch=choch,tf=tf)
                    r,s=rf570(data,p,v,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_pivot,D(12))
                    self.assertEqual(r.private_rf_bar.close,D(13))
                    self.assertFalse(s["phases"][-1]["action_eligible"])
                    self.assertNotIn("private_rf_bar",json.dumps(s))

    def test_wrong_event_revision_or_clock_blocks(self):
        data,p,v=fixture570()
        for q in (replace(p,early_event_id="wrong"),replace(p,rf_event_id="wrong"),
                  replace(p,early_revision="wrong"),replace(p,rf_revision="wrong"),
                  replace(p,rf_known_at_utc=p.rf_known_at_utc+timedelta(seconds=1)),
                  replace(p,known_at_utc=p.known_at_utc+timedelta(seconds=1))):
            self.assertIs(rf570(data,q,v)[0].state,RangeState385.BLOCKED)

    def test_no_implicit_support_or_sequence(self):
        data,p,v=fixture570()
        for g in (replace(p.prior,candidate_k_near=None),replace(p.prior,candidate_k_near=D(0)),
                  replace(p.prior,trend=replace(p.prior.trend,intermediate=None)),
                  replace(p.prior,trend=None)):
            self.assertIs(rf570(data,replace(p,prior=g),v)[0].state,RangeState385.BLOCKED)

    def test_invalid_configuration(self):
        _,p,_=fixture570()
        for q in (replace(p,prior=None),replace(p,policy_version=""),
                  replace(p,early_known_at_utc=p.early_known_at_utc.replace(tzinfo=None)),
                  replace(p,prior=replace(p.prior,rf=None))):
            with self.assertRaises(ValueError):
                _validate570(q)
