"""§518 fictional closed M15 higher-low and reclaim event."""
from dataclasses import replace
from datetime import timedelta, timezone
from decimal import Decimal as D
import unittest
from unittest.mock import patch

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b2_early518 import B2EarlyPlan518, _early518, _shape518
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_pullback517 import model517
from test_causal_indicators import make_bar,snap
from test_s2_rally449 import alter


def model518(*, close=D(14), second_low=D(11), k=D(0)):
    inputs,p = model517(k=k)
    rows = inputs.snapshots_for(Timeframe.M15)
    start = rows[-1].market_bar_key.bar_start_utc
    values = ((D(12),D(13)),(second_low,D(12)),(D(12),D(13)),(D(12),D(13)),(D(12),close))
    new = tuple(snap(make_bar(3400+i,timeframe=Timeframe.M15,start=start+timedelta(minutes=20*(i+1)),
                             open_price=D(12),high=max(D(13),c),low=min(l,c),close=c)) for i,(l,c) in enumerate(values))
    target = new[-1].selected
    plan = B2EarlyPlan518(p,6,3,B2PivotPolicy516(1,1,TiePolicy.STRICT_V1),
                          target.source_event_ids[0],target.observation_revision.source_revision_or_payload_digest,target.verified_at_utc)
    return alter(inputs,Timeframe.M15,rows+new),plan


class B2Early518Tests(unittest.TestCase):
    def test_closed_hl_reclaim_both_strategies(self):
        for strategy in Strategy:
            inputs,p = model518()
            row,_ = run(inputs,p,strategy)
            result = row.private_preview.assessments[-1][1]
            self.assertIs(result.state,S1State439.MATCH)
            self.assertEqual(result.private_hl,D(11))
            self.assertEqual(result.private_reclaim_level,D(13))
            self.assertEqual(result.private_event_id,p.event_id)
            self.assertFalse(row.private_preview.action_eligible)

    def test_flat_low_or_close_at_boundary_or_prior_distance(self):
        for kw,state in ((dict(second_low=D(10)),S1State439.NONMATCH),(dict(close=D(13)),S1State439.NONMATCH),
                         (dict(k=None),S1State439.BLOCKED)):
            inputs,p = model518(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,state)

    def test_event_identity_revision_clock(self):
        inputs,p = model518()
        for bad in (replace(p,event_id="wrong"),replace(p,event_revision="wrong"),
                    replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1))):
            self.assertIs(run(inputs,bad)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_missing_target_or_causal_path(self):
        inputs,p = model518()
        rows = inputs.snapshots_for(Timeframe.M15)
        self.assertIs(run(alter(inputs,Timeframe.M15,rows[:-1]),p)[0].private_preview.assessments[-1][1].state,S1State439.MISSING)
        for name in ("eligible516","sequence516"):
            with patch("swing_trading.b2_early518."+name,return_value=None):
                self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_invalid_plan(self):
        inputs,p = model518()
        for bad in (replace(p,prior=None),replace(p,target_index=True),replace(p,higher_low_index=2),
                    replace(p,event_id=""),replace(p,event_revision=""),replace(p,event_known_at_utc=None),
                    replace(p,target_index=512),replace(p,event_known_at_utc=p.event_known_at_utc.astimezone(timezone(timedelta(hours=7))))):
            self.assertIsNone(run(inputs,bad)[0].private_preview)

    def test_shape_rejects_missing_support_and_prior_cross(self):
        inputs,p = model518()
        prior = run(inputs,p.prior)[0].private_preview.assessments[-1][1]
        bars = [x.selected for x in inputs.snapshots_for(Timeframe.M15)]
        for ctx in (replace(prior.private_context,private_support=None),
                    replace(prior.private_context,private_d1_hl=None)):
            self.assertIs(_shape518(p,replace(prior,private_context=ctx),bars[:-1],bars[-1],D(11)).state,S1State439.BLOCKED)
        path = bars[:-1]
        path[-1] = replace(path[-1],high=D(14),close=D(14))
        self.assertIs(_shape518(p,prior,path,bars[-1],D(11)).state,S1State439.NONMATCH)
        path = bars[:-1]
        path[2] = replace(path[2],low=D(8))
        self.assertIs(_shape518(p,prior,path,bars[-1],D(11)).state,S1State439.NONMATCH)
