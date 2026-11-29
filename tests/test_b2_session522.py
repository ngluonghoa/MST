"""§522 fictional later raw session, no fill or order authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b2_session522 import B2SessionPlan522
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_entry521 import model521
from test_causal_indicators import make_bar,snap
from test_s2_rally449 import alter


def model522(tf=Timeframe.M15, strategy=Strategy.SHORT, *, close=D(17), low=D(12), extra=False, extension=D(2)):
    inputs,p = model521(tf,strategy,extension=extension)
    rows = inputs.snapshots_for(tf)
    known = p.prior.prior.event_known_at_utc
    step = timedelta(minutes=20 if tf is Timeframe.M15 else 65)
    added = []
    for i in range(2 if extra else 1):
        start = known+step*(i+1)
        bar = make_bar(3600+i,timeframe=tf,start=start,open_price=close,high=max(D(18),close),low=min(low,close),close=close)
        if tf is Timeframe.H1:
            end = start+timedelta(hours=1)
            rev = replace(bar.observation_revision,first_known_time_utc=end,retrieved_at_utc=end+timedelta(minutes=1))
            bar = replace(bar,bar_end_utc=end,retrieved_at_utc=end+timedelta(minutes=1),
                          verified_at_utc=end+timedelta(minutes=2),observation_revision=rev)
        added.append(snap(bar))
    key = added[-1].market_bar_key
    band = B8PriceBand426(key.instrument_id,key.exchange,key.calendar_version,key.session_period_id,
                          "fictional-band-v1",known,D(2),D(30),D(1))
    return alter(inputs,tf,rows+tuple(added)),B2SessionPlan522(p,len(rows)+len(added)-1,band)


class B2Session522Tests(unittest.TestCase):
    def test_both_frames_strategies_and_recomputed_risk(self):
        for tf in (Timeframe.M15,Timeframe.H1):
            for strategy in Strategy:
                inputs,p = model522(tf,strategy)
                row,_ = run(inputs,p,strategy)
                r = row.private_preview.assessments[-1][1]
                self.assertIs(r.state,S1State439.MATCH)
                self.assertEqual(r.private_candidate.close,D(17))
                self.assertEqual(r.private_risk.private_reference,D(17))
                self.assertEqual(r.private_risk.private_stop,r.private_prior.private_prior.private_stop)
                self.assertTrue(r.private_band.candidate_match)
                self.assertFalse(row.private_preview.action_eligible)

    def test_missed_entry_and_stop(self):
        for kw in (dict(close=D(20)),dict(close=D(16)),dict(low=D(8))):
            inputs,p = model522(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.NONMATCH)

    def test_first_later_or_missing(self):
        inputs,p = model522(extra=True)
        self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        inputs,p = model522()
        self.assertIs(run(inputs,replace(p,target_index=p.target_index+1))[0].private_preview.assessments[-1][1].state,S1State439.MISSING)

    def test_session_scope_tick_and_clock(self):
        inputs,p = model522()
        for b in (replace(p.band,session_period_id="wrong"),replace(p.band,tick=D(2)),
                  replace(p.band,known_at_utc=inputs.as_of_utc)):
            self.assertIs(run(inputs,replace(p,band=b))[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_prior_gate(self):
        inputs,p = model522(extension=D(0))
        self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_invalid_plan(self):
        inputs,p = model522()
        for bad in (replace(p,prior=None),replace(p,target_index=True),replace(p,target_index=p.prior.prior.prior.target_index),
                    replace(p,band=None)):
            self.assertIsNone(run(inputs,bad)[0].private_preview)
