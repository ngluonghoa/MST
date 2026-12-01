"""§581 cost-aware measured base risk, fictional only."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b4_risk542 import B4RiskTerms542
from swing_trading.b8_causal_execution579 import B8RiskPlan581, inspect_b8_risk581_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_market580 import fixture580


def fixture581(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    d,p,v=fixture580(tf,strategy,tod)
    rf=d.snapshots_for(tf)[p.prior.prior.rf.breakout_index].selected
    stop=sum(s.selected.bar_end_utc<=rf.market_bar_key.bar_start_utc for s in d.snapshots_for(Timeframe.D1))
    terms=B4RiskTerms542(strategy,"fixture-risk",rf.market_bar_key.bar_start_utc,stop-15,stop,
        D(0),D(0),D(0),D(0),D(0),D(0),D(".4"))
    return d,B8RiskPlan581(p,terms),v


def result581(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_risk581_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Risk581Tests(unittest.TestCase):
    def test_both_frames_and_costs(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            d,p,v=fixture581(tf)
            r=result581(d,p,v)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            q=result581(d,replace(p,terms=replace(p.terms,buy_slippage_rate=D(".01"))),v)
            self.assertGreater(q.private_net_risk,r.private_net_risk)
            self.assertLess(q.private_net_reward,r.private_net_reward)

    def test_uncalibrated_and_wrong_strategy(self):
        d,p,v=fixture581()
        self.assertIs(result581(d,replace(p,terms=replace(p.terms,candidate_min_net_rr=None)),v).state,RangeState385.DISTANCE)
        self.assertIs(result581(d,replace(p,terms=replace(p.terms,strategy=Strategy.SWING)),v).state,RangeState385.BLOCKED)

    def test_stale_atr(self):
        d,p,v=fixture581()
        q=replace(p.terms,atr_start=p.terms.atr_start-1,atr_stop=p.terms.atr_stop-1)
        self.assertIs(result581(d,replace(p,terms=q),v).state,RangeState385.BLOCKED)
