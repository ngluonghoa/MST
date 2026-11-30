"""§533 fictional B3 later raw session, frozen-range invalidation and no fill."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b3_session533 import B3SessionPlan533
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_confirm530 import _bar530, proof530
from test_b3_entry532 import model532
from test_b3_range527 import run527
from test_causal_indicators import snap
from test_s2_rally449 import alter


def model533(*, variant="B3/E_BOS_UP", frame=Timeframe.H1, strategy=Strategy.SHORT,
             close=D(99), low=D(91), extra=False, extension=D(100), daily_close=None):
    inputs,p = model532(variant=variant,frame=frame,strategy=strategy,extension=extension)
    g=p.prior.prior
    known=g.event_known_at_utc
    start=known
    if daily_close is not None:
        if frame is not Timeframe.H1:
            raise ValueError("fixture daily tail requires H1")
        daily=inputs.snapshots_for(Timeframe.D1)
        daily_bar=_bar530(5338,Timeframe.D1,known+timedelta(minutes=1),daily_close,max(D(100),daily_close))
        inputs=alter(inputs,Timeframe.D1,daily+(daily_bar,))
        start=daily_bar.selected.verified_at_utc
    rows=inputs.snapshots_for(frame)
    step=timedelta(days=1) if frame is Timeframe.D1 else timedelta(minutes=75)
    added=[]
    for i in range(2 if extra else 1):
        q=_bar530(5330+i,frame,start+step*(i+1),close,max(D(100),close))
        added.append(snap(replace(q.selected,low=min(low,close))))
    key=added[-1].market_bar_key
    idx=len(rows)+len(added)-1
    daily_stop=idx if frame is Timeframe.D1 else len(inputs.snapshots_for(Timeframe.D1))
    band=B8PriceBand426(key.instrument_id,key.exchange,key.calendar_version,key.session_period_id,
                        "fictional-band-v1",known,D(80),D(120),D(1))
    return alter(inputs,frame,rows+tuple(added)),B3SessionPlan533(p,idx,daily_stop,band)


class B3Session533Tests(unittest.TestCase):
    def test_both_variants_frames_strategies_and_later_risk(self):
        for variant in ("B3/E_BOS_UP","B3/E_FALSE_BREAK"):
            for frame in (Timeframe.H1,Timeframe.D1):
                for strategy in Strategy:
                    inputs,p=model533(variant=variant,frame=frame,strategy=strategy,close=D(100))
                    row,_=run527(inputs,p,variant,strategy)
                    r=row.private_preview.assessments[-1][1]
                    self.assertIs(r.state,RangeState385.MATCH)
                    self.assertEqual(r.private_candidate.close,D(100))
                    self.assertEqual(r.private_risk.private_reference,D(100))
                    self.assertEqual(r.private_risk.private_net_rr,D(1))
                    self.assertTrue(r.private_band.candidate_match)
                    self.assertFalse(row.private_preview.action_eligible)

    def test_price_cap_pivot_stop_and_range(self):
        for kw in (dict(close=D(101)),dict(close=D(97)),dict(low=D(90)),dict(close=D(89))):
            inputs,p=model533(**kw)
            self.assertIs(proof530(inputs,p)[0].state,RangeState385.NONMATCH)

    def test_first_later_and_missing(self):
        inputs,p=model533(extra=True)
        self.assertIs(proof530(inputs,p)[0].state,RangeState385.BLOCKED)
        inputs,p=model533()
        self.assertIs(proof530(inputs,replace(p,target_index=p.target_index+1))[0].state,RangeState385.MISSING)

    def test_daily_tail_invalidation_and_omission(self):
        for close,state in ((D(89),RangeState385.NONMATCH),(D(100),RangeState385.MATCH)):
            inputs,p=model533(daily_close=close)
            self.assertIs(proof530(inputs,p)[0].state,state)
            self.assertIs(proof530(inputs,replace(p,d1_stop=p.d1_stop-1))[0].state,RangeState385.BLOCKED)

    def test_session_scope_tick_and_clock(self):
        inputs,p=model533()
        for band in (replace(p.band,session_period_id="wrong"),replace(p.band,tick=D(2)),
                     replace(p.band,known_at_utc=inputs.as_of_utc)):
            self.assertIs(proof530(inputs,replace(p,band=band))[0].state,RangeState385.BLOCKED)

    def test_prior_and_invalid_config(self):
        inputs,p=model533(extension=D(0))
        self.assertIs(proof530(inputs,p)[0].state,RangeState385.BLOCKED)
        inputs,p=model533()
        for bad in (replace(p,prior=None),replace(p,target_index=True),replace(p,d1_stop=True),
                    replace(p,d1_stop=p.d1_stop-1),replace(p,band=None)):
            self.assertIsNone(run527(inputs,bad)[0].private_preview)
