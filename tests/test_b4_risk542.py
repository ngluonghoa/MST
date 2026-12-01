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

    def test_rejects_invalid_risk_terms_and_resistance_witnesses(self):
        from swing_trading.b4_risk542 import _validate542
        _, p = fixture542()
        r = p.terms
        for bad in (
            replace(p, terms=None),
            replace(p, terms=replace(r, strategy="SHORT")),
            replace(p, terms=replace(r, policy_version=" ")),
            replace(p, terms=replace(r, known_at_utc=r.known_at_utc.replace(tzinfo=None))),
            replace(p, terms=replace(r, atr_start=True)),
            replace(p, terms=replace(r, atr_start=r.atr_stop-1)),
            replace(p, terms=replace(r, sell_fee_rate=D(".6"), sell_tax_rate=D(".5"))),
            replace(p, terms=replace(r, candidate_stop_buffer_atr=D("-1"))),
            replace(p, terms=replace(r, candidate_min_net_rr=D("NaN"))),
            replace(p, resistance_start=p.resistance_index),
            replace(p, resistance_index=p.prior.d1_stop-1),
        ):
            with self.subTest(plan=bad):
                with self.assertRaises(ValueError):
                    _validate542(bad)

    def test_defensive_net_risk_and_shape_boundaries(self):
        from swing_trading.b4_risk542 import _net542, _shape542
        inputs, p = fixture542()
        prior = risk542(inputs, p)[0].private_prior
        r = p.terms
        missing = replace(prior, private_prior=replace(prior.private_prior, private_hl=None))
        self.assertEqual(_shape542(r, missing, D(27), D(45), D(2)).reason,
                         "RF_CONFIRMED_HL_MISSING")
        self.assertEqual(_shape542(r, prior, D(27), D(26), D(2)).reason,
                         "RF_INVALID_LONG_GEOMETRY")
        self.assertEqual(_shape542(replace(r, candidate_stop_buffer_atr=D(20)),
                                   prior, D(27), D(45), D(2)).state, RangeState385.NONMATCH)
        self.assertEqual(_net542(r, prior, D(18), D(18), D(45), D(2)).reason,
                         "RF_NONPOSITIVE_NET_RISK")
        costly = replace(r, sell_fee_rate=D(".5"))
        out = _net542(costly, prior, D(27), D(18), D(45), D(2))
        self.assertEqual(out.state, RangeState385.NONMATCH)
        self.assertLess(out.private_net_reward, D(0))

    def test_unresolved_prior_atr_and_resistance_fail_closed(self):
        from unittest.mock import patch
        from swing_trading.b4_risk542 import _risk542
        inputs, p = fixture542()
        prior = risk542(inputs, p)[0].private_prior
        blocked = replace(prior, state=RangeState385.BLOCKED)
        self.assertEqual(_risk542(inputs, p, Strategy.SHORT, blocked).reason,
                         "B4_RF_GEOMETRY_NOT_MATCHED")
        with patch("swing_trading.b4_risk542.eligible516", return_value=None):
            self.assertEqual(_risk542(inputs, p, Strategy.SHORT, prior).reason,
                             "RF_SCOPE_UNRESOLVED")
        for atr in (None, D(0), D(-1)):
            with patch("swing_trading.b4_risk542.inspect_target_d1_atr", return_value=atr):
                self.assertEqual(_risk542(inputs, p, Strategy.SHORT, prior).reason,
                                 "RF_LATEST_D1_ATR_UNRESOLVED")

    def test_resistance_history_pivot_and_breach_boundaries(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from swing_trading.b4_risk542 import _resistance542
        from swing_trading.s1_context_preview439 import S1State439
        inputs, p = fixture542()
        target = inputs.snapshots_for(p.prior.timeframe)[p.prior.target_index].selected
        prefix = "swing_trading.b4_risk542."
        for source_state, expected in ((S1State439.MISSING, RangeState385.MISSING),
                                       (S1State439.BLOCKED, RangeState385.BLOCKED)):
            with patch(prefix+"history516", return_value=(None, source_state)):
                self.assertEqual(_resistance542(inputs, p, target), (None, expected))
        for pivot_state, expected in ((S1State439.BLOCKED, RangeState385.BLOCKED),
                                      (S1State439.NONMATCH, RangeState385.NONMATCH)):
            with patch(prefix+"pivot516", return_value=(SimpleNamespace(pivot_price=None), pivot_state)):
                self.assertEqual(_resistance542(inputs, p, target), (None, expected))
        with patch(prefix+"sequence516", return_value=None):
            self.assertEqual(_resistance542(inputs, p, target), (None, RangeState385.BLOCKED))
        bars = [SimpleNamespace(close=D(46)) for _ in range(p.prior.d1_stop)]
        with patch(prefix+"sequence516", return_value=bars):
            self.assertEqual(_resistance542(inputs, p, target), (None, RangeState385.NONMATCH))
