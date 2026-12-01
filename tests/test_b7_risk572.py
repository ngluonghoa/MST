"""§572 fictional B7 structural net-risk candidate."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b4_risk542 import B4RiskTerms542
from swing_trading.b7_risk572 import B7RiskPlan572,_validate572
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_bound570 import rf570
from test_b7_market571 import fixture571


def fixture572(*,choch=False,tf=Timeframe.M15,strategy=Strategy.SHORT,threshold=D(".1")):
    data,p,v=fixture571(choch=choch,tf=tf)
    r=B4RiskTerms542(strategy,"fictional-risk-policy",p.prior.known_at_utc,45,60,D(".2"),
        D(0),D(0),D(0),D(0),D(0),threshold)
    return data,B7RiskPlan572(p,r,0,10,B2PivotPolicy516(1,1,TiePolicy.STRICT_V1)),v


class B7Risk572Tests(unittest.TestCase):
    def test_both_variants_frames_strategies(self):
        for choch in (False,True):
            for tf in (Timeframe.M15,Timeframe.H1):
                for strategy in Strategy:
                    data,p,v=fixture572(choch=choch,tf=tf,strategy=strategy)
                    r,s=rf570(data,p,v,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_upper_pivot,D(12))
                    self.assertLess(r.private_stop,r.private_base_floor)
                    self.assertEqual(r.private_target,D(23))
                    self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_no_default_and_strict_threshold(self):
        for k,state in ((None,RangeState385.DISTANCE),(D(100),RangeState385.NONMATCH)):
            data,p,v=fixture572(threshold=k)
            self.assertIs(rf570(data,p,v)[0].state,state)

    def test_policy_scope_late_clock_and_stale_atr(self):
        data,p,v=fixture572()
        for q in (replace(p.terms,strategy=Strategy.SWING),
                  replace(p.terms,known_at_utc=data.as_of_utc),replace(p.terms,atr_start=44,atr_stop=59)):
            self.assertIs(rf570(data,replace(p,terms=q),v)[0].state,RangeState385.BLOCKED)

    def test_invalid_config_and_resistance(self):
        data,p,v=fixture572()
        self.assertIsNot(rf570(data,replace(p,resistance_index=11),v)[0].state,RangeState385.MATCH)
        for q in (replace(p,prior=None),replace(p,resistance_index=True),
                  replace(p,terms=replace(p.terms,candidate_stop_buffer_atr=D(-1)))):
            with self.assertRaises(ValueError):
                _validate572(q)

    def test_net_geometry_and_costs(self):
        from swing_trading.b7_risk572 import _net572
        data,p,v=fixture572()
        r,_=rf570(data,p,v)
        base=(r.private_upper_pivot,r.private_base_floor)
        for ref,target,terms in ((base[0],r.private_target,p.terms),
                                 (r.private_reference,r.private_reference,p.terms),
                                 (r.private_reference,r.private_target,replace(p.terms,candidate_stop_buffer_atr=D(10000)))):
            result=_net572(terms,r.private_prior,ref,target,r.private_atr,base)
            self.assertIs(result.state,RangeState385.NONMATCH)
