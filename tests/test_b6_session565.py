"""§565 B6 later raw session and recalculated risk synthetic regressions."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b6_session565 import B6SessionPlan565, _validate565
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b6_entry564 import fixture564
from test_b6_volume562 import rf562
from test_causal_indicators import make_bar, snap
from test_s2_rally449 import alter


def fixture565(*,compression=False,strategy=Strategy.SHORT,close=D(114),low=D(112),extra=False):
    data,p,variant=fixture564(compression=compression,strategy=strategy)
    volume=p.prior.prior
    rows=data.snapshots_for(Timeframe.D1)
    known=volume.event_known_at_utc
    added=tuple(snap(make_bar(56500+i,timeframe=Timeframe.D1,start=known+timedelta(days=i+1),
        open_price=close,close=close,high=max(D(115),close),low=min(low,close)))
        for i in range(2 if extra else 1))
    key=added[-1].market_bar_key
    band=B8PriceBand426(key.instrument_id,key.exchange,key.calendar_version,key.session_period_id,
        "fictional-b6-band",known,D(50),D(200),D(1))
    index=len(rows)+len(added)-1
    return alter(data,Timeframe.D1,rows+added),B6SessionPlan565(p,index,index,band),variant


class B6Session565Tests(unittest.TestCase):
    def test_both_variants_and_strategies_recomputed_risk(self):
        for compression in (False,True):
            for strategy in Strategy:
                data,p,variant=fixture565(compression=compression,strategy=strategy)
                proof,safe=rf562(data,p,variant,strategy)
                self.assertIs(proof.state,RangeState385.MATCH,proof.reason)
                self.assertEqual(proof.private_candidate.close,D(114))
                self.assertEqual(proof.private_risk.private_reference,D(114))
                self.assertFalse(safe["phases"][-1]["action_eligible"])

    def test_no_chase_and_base_invalidation(self):
        for kw in (dict(close=D(120)),dict(close=D(110)),dict(low=D(70))):
            data,p,variant=fixture565(**kw)
            self.assertIs(rf562(data,p,variant)[0].state,RangeState385.NONMATCH)

    def test_first_later_and_missing(self):
        data,p,variant=fixture565(extra=True)
        self.assertIs(rf562(data,p,variant)[0].state,RangeState385.BLOCKED)
        data,p,variant=fixture565()
        self.assertIs(rf562(data,replace(p,target_index=p.target_index+1,d1_stop=p.d1_stop+1),variant)[0].state,
                      RangeState385.MISSING)

    def test_band_scope_clock_and_explicit_plan(self):
        data,p,variant=fixture565()
        for b in (replace(p.band,session_period_id="wrong"),replace(p.band,tick=D(5)),
                  replace(p.band,known_at_utc=data.as_of_utc)):
            self.assertIs(rf562(data,replace(p,band=b),variant)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,target_index=True),replace(p,d1_stop=True)):
            with self.assertRaises(ValueError):
                _validate565(q)

    def test_incomplete_geometry_never_becomes_a_later_entry(self):
        from swing_trading.b6_session565 import _grid565, _intact565, _session565
        data,p,v=fixture565()
        result,_=rf562(data,p,v)
        entry=result.private_prior
        risk=entry.private_prior
        target=result.private_candidate
        for field in ("private_max_entry","private_pivot"):
            self.assertIs(_grid565(p,replace(entry,**{field:None}),target).state,RangeState385.BLOCKED)
        for field in ("private_stop","private_target","private_atr","private_base_floor"):
            bad=replace(entry,private_prior=replace(risk,**{field:None}))
            self.assertIs(_grid565(p,bad,target).state,RangeState385.BLOCKED)
        for field in ("private_stop","private_base_floor"):
            self.assertIs(_intact565(replace(risk,**{field:None}),[target]),RangeState385.BLOCKED)
        bad=replace(entry,private_prior=replace(risk,private_prior=replace(risk.private_prior,private_volume_bar=None)))
        self.assertIs(_session565(data,p,bad).state,RangeState385.BLOCKED)

    def test_daily_prefix_and_rf_index_fail_closed(self):
        from swing_trading.b6_session565 import _daily565, _index565
        data,p,v=fixture565()
        result,_=rf562(data,p,v)
        risk=result.private_prior.private_prior
        target=result.private_candidate
        daily=data.snapshots_for(Timeframe.D1)
        self.assertIs(_daily565(data,replace(p,d1_stop=len(daily)+1),risk,target),RangeState385.MISSING)
        self.assertIs(_daily565(data,replace(p,d1_stop=p.d1_stop-1),risk,target),RangeState385.BLOCKED)
        with self.assertRaises(ValueError):
            _validate565(replace(p,d1_stop=p.d1_stop+1))
        volume=p.prior.prior.prior
        with self.assertRaises(ValueError):
            _index565(replace(volume,prior=replace(volume.prior,rf=None)))
