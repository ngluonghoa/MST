"""§550 fictional exact former-pivot retest and observed-session boundary."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b5_breakout549 import B5BreakoutPlan549
from swing_trading.b5_retest550 import B5RetestPlan550, _validate550
from swing_trading.contracts import Strategy
from swing_trading.engine import evaluate_baseline_preview
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_baseline_engine375 import request, row
from test_causal_indicators import make_bar, snap
from test_s6_breakout479 import fixture as origin_fixture
from test_s2_rally449 import alter


def fixture550(tf=Timeframe.H1, *, low=D(15), prior=D(16), close=D(16), window=2, k=D(0)):
    inputs,o=origin_fixture(tf)
    rows=inputs.snapshots_for(Timeframe.M15)
    start=len(rows)
    extra=tuple(snap(make_bar(5500+i,timeframe=Timeframe.M15,
        start=o.event_known_at_utc+timedelta(minutes=20*(i+1)),
        open_price=c,high=max(D(17),c),low=l,close=c))
        for i,(l,c) in enumerate(((min(D("15.5"),prior),prior),(low,close))))
    inputs=alter(inputs,Timeframe.M15,rows+extra)
    return inputs,B5RetestPlan550(B5BreakoutPlan549(o),start,start+1,0,
        len(inputs.snapshots_for(Timeframe.D1)),"fictional-window-v1",o.bar_start_utc,window,k)


def evaluate550(inputs,p,variant="B5/E_RECLAIM",strategy=Strategy.SHORT):
    result=evaluate_baseline_preview(inputs,requests=(request("B5",p,strategy=strategy,variant=variant),))
    a=row(result,"B5",strategy).private_preview.assessments
    safe=next(x for x in result.safe_phase_summary()["zones"]
              if x["zone_id"]=="B5" and x["strategy"]==strategy.value)
    return a,safe


class B5Retest550Tests(unittest.TestCase):
    def test_both_variants_frames_strategies_and_exact_pivot(self):
        for tf in (Timeframe.H1,Timeframe.D1):
            for variant in ("B5/E_RECLAIM","B5/E_FAILED_BREAK"):
                for strategy in Strategy:
                    inputs,p=fixture550(tf)
                    a,safe=evaluate550(inputs,p,variant,strategy)
                    g=a[-1][1]
                    self.assertIs(g.state,RangeState385.MATCH,g.reason)
                    self.assertEqual((g.private_pivot,g.private_sessions,g.private_distance_atr),(D(15),2,D(0)))
                    self.assertFalse(safe["phases"][1]["action_eligible"])
                    self.assertNotIn(p.prior.origin.event_id,json.dumps(safe))

    def test_window_threshold_and_approach(self):
        for kw,state in ((dict(window=1),RangeState385.NONMATCH),(dict(window=None),RangeState385.DISTANCE),
                         (dict(k=None),RangeState385.DISTANCE),(dict(low=D("15.5")),RangeState385.NONMATCH),
                         (dict(prior=D(15)),RangeState385.NONMATCH)):
            inputs,p=fixture550(**kw)
            self.assertIs(evaluate550(inputs,p)[0][-1][1].state,state)

    def test_missing_origin_or_causal_path(self):
        inputs,p=fixture550()
        rows=inputs.snapshots_for(Timeframe.M15)
        self.assertIs(evaluate550(alter(inputs,Timeframe.M15,rows[:-1]),p)[0][-1][1].state,RangeState385.MISSING)
        bad=replace(p,prior=replace(p.prior,origin=replace(p.prior.origin,event_id="wrong")))
        self.assertIs(evaluate550(inputs,bad)[0][-1][1].state,RangeState385.BLOCKED)
        self.assertIs(evaluate550(inputs,replace(p,history_start=p.target_index))[0][-1][1].state,RangeState385.BLOCKED)
        late=snap(replace(rows[-2].selected,verified_at_utc=rows[-1].market_bar_key.bar_start_utc+timedelta(seconds=1)))
        self.assertIs(evaluate550(alter(inputs,Timeframe.M15,rows[:-2]+(late,rows[-1])),p)[0][-1][1].state,RangeState385.BLOCKED)

    def test_stale_atr_and_invalid_configuration(self):
        inputs,p=fixture550(Timeframe.D1)
        self.assertIs(evaluate550(inputs,replace(p,atr_stop=p.atr_stop-1))[0][-1][1].state,RangeState385.BLOCKED)
        for bad in (replace(p,prior=None),replace(p,target_index=True),replace(p,atr_start=p.atr_stop-1),
                    replace(p,history_start=p.target_index+1),replace(p,policy_version=" "),
                    replace(p,policy_known_at_utc=p.policy_known_at_utc.replace(tzinfo=None)),
                    replace(p,policy_known_at_utc=p.policy_known_at_utc+timedelta(seconds=1)),
                    replace(p,candidate_max_sessions=16),replace(p,candidate_near_atr=D(-1))):
            with self.assertRaises(ValueError):
                _validate550(bad)
