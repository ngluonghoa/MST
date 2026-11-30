"""§542 fictional B4 structural HL stop and causal D1 resistance risk."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b4_risk542 import B4RiskPlan542, B4RiskTerms542
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_confirm541 import fixture541
from test_b4_transition538 import evaluate
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture542(strategy=Strategy.SHORT, *, k=D(0.5), resistance=D(45), fee=D(0)):
    inputs,p=fixture541(Timeframe.D1,Timeframe.H1)
    daily=inputs.snapshots_for(Timeframe.D1)
    index=2
    row=daily[index].selected
    inputs=alter(inputs,Timeframe.D1,daily[:index]+(snap(replace(row,high=resistance)),)+daily[index+1:])
    rf=inputs.snapshots_for(p.timeframe)[p.target_index].selected
    terms=B4RiskTerms542(strategy,"fictional-risk-v1",rf.market_bar_key.bar_start_utc-timedelta(seconds=1),
        0,p.d1_stop,D(0),fee,fee,D(0),D(0),D(0),k)
    return inputs,B4RiskPlan542(p,terms,0,index,B2PivotPolicy516(1,1,TiePolicy.STRICT_V1))


def risk542(inputs,p,strategy=Strategy.SHORT):
    r,s=evaluate(inputs,p,strategy)
    return r.private_preview.assessments[-1][1],s


class B4Risk542Tests(unittest.TestCase):
    def test_both_strategies_structural_stop_target(self):
        for strategy in Strategy:
            inputs,p=fixture542(strategy)
            r,s=risk542(inputs,p,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertEqual((r.private_reference,r.private_stop,r.private_target),(D(27),D(18),D(45)))
            self.assertEqual(r.private_net_rr,D(2))
            self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_costs_and_missing_threshold(self):
        for k,fee,state in ((None,D(0),RangeState385.DISTANCE),
                             (D(2),D(".01"),RangeState385.NONMATCH),
                             (D(2),D(0),RangeState385.MATCH)):
            inputs,p=fixture542(k=k,fee=fee)
            self.assertIs(risk542(inputs,p)[0].state,state)

    def test_causal_resistance_and_policy(self):
        inputs,p=fixture542()
        for bad in (replace(p,resistance_index=1),
                    replace(p,terms=replace(p.terms,strategy=Strategy.SWING)),
                    replace(p,terms=replace(p.terms,known_at_utc=p.prior.event_known_at_utc))):
            self.assertIsNot(risk542(inputs,bad)[0].state,RangeState385.MATCH)

    def test_invalid_config(self):
        inputs,p=fixture542()
        for bad in (replace(p,resistance_index=True),replace(p,terms=replace(p.terms,buy_fee_rate=D(-1))),
                    replace(p,terms=replace(p.terms,candidate_min_net_rr=D(0))),replace(p,prior=None)):
            _,s=evaluate(inputs,bad)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))
