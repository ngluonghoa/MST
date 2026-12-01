"""§583 first later raw bar, never an assumed fill."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b8_causal_execution579 import B8SessionPlan583, inspect_b8_session583_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import PriceBasis, Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_entry582 import fixture582
from test_b8_dual_basis434 import rekey
from test_b8_full_base436 import _replace_bucket
from test_causal_indicators import make_bar


def fixture583(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False,price=D(16)):
    d,p,v=fixture582(tf,strategy,tod)
    g=p.prior.prior.prior.prior
    rows=d.snapshots_for(tf)
    rf=rows[g.rf.breakout_index].selected
    begin=rf.market_bar_key.bar_start_utc+timedelta(days=2)
    bar=make_bar(58000,timeframe=tf,start=begin,open_price=price,high=max(D(17),price),
        low=price,close=price,volume=100)
    if tf is Timeframe.H1:
        end=begin+timedelta(hours=1)
        rev=replace(bar.observation_revision,first_known_time_utc=end,retrieved_at_utc=end+timedelta(minutes=1))
        bar=replace(bar,bar_end_utc=end,retrieved_at_utc=rev.retrieved_at_utc,
                    verified_at_utc=end+timedelta(minutes=2),observation_revision=rev)
    target=rekey(bar,PriceBasis.RAW,"raw-stream")
    d=_replace_bucket(d,tf,rows+(target,))
    stop=p.prior.terms.atr_stop+(1 if tf is Timeframe.D1 else 0)
    return d,B8SessionPlan583(p,len(rows),stop),v


def result583(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_session583_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Session583Tests(unittest.TestCase):
    def test_later_both_frames(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            d,p,v=fixture583(tf)
            r=result583(d,p,v)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertEqual(r.private_candidate.close,D(16))

    def test_invalidation_and_missing(self):
        d,p,v=fixture583(price=D(14))
        self.assertIs(result583(d,p,v).state,RangeState385.NONMATCH)
        d,p,v=fixture583()
        d=_replace_bucket(d,Timeframe.D1,d.snapshots_for(Timeframe.D1)[:-1])
        self.assertIs(result583(d,p,v).state,RangeState385.MISSING)

    def test_wrong_d1_context(self):
        d,p,v=fixture583()
        with self.assertRaises(ValueError):
            result583(d,replace(p,d1_stop=p.d1_stop-1),v)
