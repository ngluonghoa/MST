"""§520 fictional structural R:R, explicit cost/slippage and strategy."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest
from unittest.mock import patch

from swing_trading.b2_risk520 import B2RiskPlan520, B2RiskTerms520, _shape520
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_confirm519 import model519
from test_b2_context516 import run


def model520(tf=Timeframe.M15, strategy=Strategy.SHORT, *, close=D(17), k=D("0.4")):
    inputs,p = model519(tf,close=close)
    terms = B2RiskTerms520(strategy,"fictional-risk-v1",p.prior.event_known_at_utc,0,p.d1_stop,
                           D("0.1"),D("0.001"),D("0.001"),D("0.001"),D("0.002"),D("0.003"),k)
    return inputs,B2RiskPlan520(p,terms)


class B2Risk520Tests(unittest.TestCase):
    def test_frames_strategy_costs_and_redaction(self):
        for tf in (Timeframe.M15,Timeframe.H1):
            for strategy in Strategy:
                inputs,p = model520(tf,strategy)
                row,safe = run(inputs,p,strategy)
                proof = row.private_preview.assessments[-1][1]
                self.assertIs(proof.state,S1State439.MATCH)
                self.assertEqual(proof.private_target,D(22))
                self.assertLess(proof.private_stop,D(10))
                self.assertEqual(proof.private_entry_factor,D("1.002")*D("1.001"))
                self.assertEqual(proof.private_exit_factor,D("0.997")*D("0.998"))
                self.assertEqual(proof.private_net_reward,D(22)*proof.private_exit_factor-D(17)*proof.private_entry_factor)
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_net_rr",json.dumps(safe))

    def test_no_default_rr_or_invented_target(self):
        for close,k,state in ((D(17),None,S1State439.DISTANCE),(D(17),D(10),S1State439.NONMATCH),
                              (D(22),D("0.4"),S1State439.NONMATCH)):
            inputs,p = model520(close=close,k=k)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,state)

    def test_strategy_and_policy_clock(self):
        inputs,p = model520()
        self.assertIs(run(inputs,p,Strategy.SWING)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        late = replace(p.terms,known_at_utc=p.prior.event_known_at_utc+timedelta(seconds=1))
        self.assertIs(run(inputs,replace(p,terms=late))[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_prior_and_atr_fail_closed(self):
        inputs,p = model520(close=D(16))
        self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        inputs,p = model520()
        for value in (None,D(0)):
            with patch("swing_trading.b2_risk520.inspect_target_d1_atr",return_value=value):
                self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_missing_levels_or_invalid_stop(self):
        inputs,p = model520()
        prior = run(inputs,p.prior)[0].private_preview.assessments[-1][1]
        early = prior.private_prior
        rc = early.private_prior
        for context in (replace(rc.private_context,private_support=None),replace(rc.private_context,private_d1_hh=None)):
            changed = replace(prior,private_prior=replace(early,private_prior=replace(rc,private_context=context)))
            self.assertIs(_shape520(p.terms,changed,D(17),D(5)).state,S1State439.BLOCKED)
        self.assertIs(_shape520(replace(p.terms,candidate_stop_buffer_atr=D(10)),prior,D(17),D(5)).state,S1State439.NONMATCH)

    def test_invalid_config(self):
        inputs,p = model520()
        for t in (replace(p.terms,atr_start=True),replace(p.terms,atr_stop=14),
                  replace(p.terms,policy_version=""),replace(p.terms,buy_fee_rate=D(1)),
                  replace(p.terms,sell_fee_rate=D("0.6"),sell_tax_rate=D("0.5")),
                  replace(p.terms,buy_slippage_rate=D("NaN")),replace(p.terms,sell_slippage_rate=D(-1)),
                  replace(p.terms,candidate_stop_buffer_atr=D(-1)),replace(p.terms,candidate_min_net_rr=D(0))):
            self.assertIsNone(run(inputs,replace(p,terms=t))[0].private_preview)

    def test_cost_can_remove_positive_gross_reward(self):
        inputs,p = model520()
        prior = run(inputs,p.prior)[0].private_preview.assessments[-1][1]
        expensive = replace(p.terms,buy_slippage_rate=D("0.5"),candidate_min_net_rr=None)
        self.assertIs(_shape520(expensive,prior,D(17),D(5)).state,S1State439.NONMATCH)
