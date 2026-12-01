"""§563 B6 structural risk synthetic regressions, no action authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b4_risk542 import B4RiskTerms542
from swing_trading.b6_risk563 import B6RiskPlan563, _validate563
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b6_volume562 import fixture562, rf562
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture563(*,compression=False,h1=False,strategy=Strategy.SHORT,threshold=D("0.1")):
    data,v,variant=fixture562(compression=compression,h1=h1)
    daily=data.snapshots_for(Timeframe.D1)
    i=2 if compression else 3
    if compression:
        changed=snap(replace(daily[i].selected,high=D(150)))
        daily=daily[:i]+(changed,)+daily[i+1:]
        data=alter(data,Timeframe.D1,daily)
        if not h1:
            vol=v.prior.rf.volume
            w=tuple(replace(x,candle=changed.selected) if x.candle.market_bar_key==changed.market_bar_key else x
                    for x in vol.witnesses)
            v=replace(v,prior=replace(v.prior,rf=replace(v.prior.rf,volume=replace(vol,witnesses=w))))
    stop=sum(s.selected.bar_end_utc<=v.known_at_utc for s in daily)
    r=B4RiskTerms542(strategy,"fictional-risk-policy",v.known_at_utc,0,stop,D("0.2"),
        D(0),D(0),D(0),D(0),D(0),threshold)
    return data,B6RiskPlan563(v,r,0,i,B2PivotPolicy516(1,1,TiePolicy.STRICT_V1)),variant


class B6Risk563Tests(unittest.TestCase):
    def test_variants_strategies_and_causal_base(self):
        for compression in (False,True):
            for strategy in Strategy:
                data,p,variant=fixture563(compression=compression,strategy=strategy)
                proof,safe=rf562(data,p,variant,strategy)
                self.assertIs(proof.state,RangeState385.MATCH,proof.reason)
                self.assertEqual(proof.private_upper_pivot,D(110))
                self.assertEqual(proof.private_base_floor,D(99) if compression else D(80))
                self.assertLess(proof.private_stop,proof.private_base_floor)
                self.assertEqual(proof.private_target,D(150) if compression else D(120))
                self.assertFalse(safe["phases"][-1]["action_eligible"])

    def test_no_default_and_high_rr(self):
        for threshold,state in ((None,RangeState385.DISTANCE),(D(100),RangeState385.NONMATCH)):
            data,p,variant=fixture563(threshold=threshold)
            self.assertIs(rf562(data,p,variant)[0].state,state)

    def test_policy_strategy_atr_and_volume_block(self):
        data,p,variant=fixture563()
        r=p.terms
        for q in (replace(p,terms=replace(r,known_at_utc=r.known_at_utc+timedelta(seconds=1))),
                  replace(p,terms=replace(r,strategy=Strategy.SWING)),
                  replace(p,terms=replace(r,atr_stop=r.atr_stop-1)),
                  replace(p,prior=replace(p.prior,candidate_min_rvol=D(3)))):
            self.assertIs(rf562(data,q,variant)[0].state,RangeState385.BLOCKED)

    def test_resistance_requires_actual_pivot_and_explicit_terms(self):
        data,p,variant=fixture563()
        self.assertIsNot(rf562(data,replace(p,resistance_index=4),variant)[0].state,RangeState385.MATCH)
        for q in (replace(p,prior=None),replace(p,resistance_index=True),
                  replace(p,terms=replace(p.terms,candidate_stop_buffer_atr=D(-1)))):
            with self.assertRaises(ValueError):
                _validate563(q)
