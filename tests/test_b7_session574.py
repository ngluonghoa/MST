"""§574 fictional B7 first later raw close, explicit D1 context retained."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b7_session574 import B7SessionPlan574,_validate574
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_entry573 import fixture573
from test_b7_bound570 import rf570
from test_causal_indicators import make_bar,snap
from test_s2_rally449 import alter


def fixture574(*,choch=False,tf=Timeframe.M15,strategy=Strategy.SHORT,close=D(14),low=D(9),extra=False):
    data,p,v=fixture573(choch=choch,tf=tf,strategy=strategy)
    known=p.prior.prior.prior.rf_known_at_utc
    rows=data.snapshots_for(tf)
    added=[]
    for i in range(2 if extra else 1):
        begin=known+timedelta(hours=2+i*2)
        bar=make_bar(57400+i,timeframe=tf,start=begin,open_price=close,close=close,
                     high=max(D(15),close),low=min(low,close))
        if tf is Timeframe.H1:
            end=begin+timedelta(hours=1)
            rev=replace(bar.observation_revision,first_known_time_utc=end,retrieved_at_utc=end+timedelta(minutes=1))
            bar=replace(bar,bar_end_utc=end,observation_revision=rev,
                retrieved_at_utc=rev.retrieved_at_utc,verified_at_utc=end+timedelta(minutes=2))
        added.append(snap(bar))
    key=added[-1].market_bar_key
    band=B8PriceBand426(key.instrument_id,key.exchange,key.calendar_version,key.session_period_id,
        "fictional-b7-band",known,D(1),D(50),D(1))
    return alter(data,tf,rows+tuple(added)),B7SessionPlan574(p,len(rows)+len(added)-1,60,band),v


class B7Session574Tests(unittest.TestCase):
    def test_both_variants_frames_strategies(self):
        for choch in (False,True):
            for tf in (Timeframe.M15,Timeframe.H1):
                for strategy in Strategy:
                    data,p,v=fixture574(choch=choch,tf=tf,strategy=strategy)
                    r,s=rf570(data,p,v,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_candidate.close,D(14))
                    self.assertEqual(r.private_risk.private_reference,D(14))
                    self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_no_chase_and_support_invalidated(self):
        for kw in (dict(close=D(24)),dict(close=D(12)),dict(low=D(1))):
            data,p,v=fixture574(**kw)
            self.assertIs(rf570(data,p,v)[0].state,RangeState385.NONMATCH)

    def test_first_later_and_missing(self):
        data,p,v=fixture574(extra=True)
        self.assertIs(rf570(data,p,v)[0].state,RangeState385.BLOCKED)
        data,p,v=fixture574()
        self.assertIs(rf570(data,replace(p,target_index=p.target_index+1),v)[0].state,RangeState385.MISSING)

    def test_band_and_daily_prefix_fail_closed(self):
        data,p,v=fixture574()
        for q in (replace(p.band,session_period_id="wrong"),replace(p.band,known_at_utc=data.as_of_utc)):
            self.assertIs(rf570(data,replace(p,band=q),v)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,target_index=True),replace(p,d1_stop=61)):
            with self.assertRaises(ValueError):
                _validate574(q)

    def test_incomplete_risk_never_later_entry(self):
        from swing_trading.b7_session574 import _grid574,_intact574
        data,p,v=fixture574()
        r,_=rf570(data,p,v)
        e=r.private_prior
        for field in ("private_stop","private_target","private_atr","private_base_floor"):
            q=replace(e,private_prior=replace(e.private_prior,**{field:None}))
            self.assertIs(_grid574(p,q,r.private_candidate).state,RangeState385.BLOCKED)
        for field in ("private_stop","private_base_floor"):
            self.assertIs(_intact574(replace(e.private_prior,**{field:None}),[r.private_candidate]),RangeState385.BLOCKED)
