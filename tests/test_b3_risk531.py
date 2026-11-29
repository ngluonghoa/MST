"""§531 fictional B3 frozen-range risk and exact causal costs."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest
from unittest.mock import patch

from swing_trading.b3_risk531 import B3RiskPlan531, B3RiskTerms531, _shape531
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_confirm530 import model530, proof530
from test_b3_range527 import run527


def model531(*, variant="B3/E_BOS_UP", frame=Timeframe.H1, strategy=Strategy.SHORT,
             close=D(99), k=D(1), buffer=D(0), costs=False):
    inputs,p = model530(variant=variant, frame=frame, target_close=close)
    bar = inputs.snapshots_for(frame)[p.target_index].selected
    fee, buy, sell = (D(".001"), D(".002"), D(".003")) if costs else (D(0), D(0), D(0))
    terms = B3RiskTerms531(strategy, "fictional-risk-v1", bar.market_bar_key.bar_start_utc,
        0, p.d1_stop, buffer, fee, fee, fee, buy, sell, k)
    return inputs,B3RiskPlan531(p,terms)


class B3Risk531Tests(unittest.TestCase):
    def test_both_variants_frames_and_strategies(self):
        for variant in ("B3/E_BOS_UP", "B3/E_FALSE_BREAK"):
            for frame in (Timeframe.H1, Timeframe.D1):
                for strategy in Strategy:
                    inputs,p = model531(variant=variant, frame=frame, strategy=strategy)
                    row,safe = run527(inputs,p,variant,strategy)
                    r = row.private_preview.assessments[-1][1]
                    self.assertIs(r.state,RangeState385.MATCH)
                    self.assertEqual((r.private_stop,r.private_target),(D(90),D(110)))
                    self.assertEqual((r.private_net_risk,r.private_net_reward),(D(9),D(11)))
                    self.assertFalse(row.private_preview.action_eligible)
                    self.assertNotIn("private_net_rr",json.dumps(safe))

    def test_exact_rr_and_no_default(self):
        for close,k,state in ((D(100),D(1),RangeState385.MATCH),
                              (D(100),D("1.00001"),RangeState385.NONMATCH),
                              (D(99),None,RangeState385.DISTANCE),
                              (D(110),D(1),RangeState385.NONMATCH)):
            inputs,p = model531(close=close,k=k)
            self.assertIs(proof530(inputs,p)[0].state,state)

    def test_explicit_cost_and_atr_buffer(self):
        inputs,p = model531(k=D(".5"),buffer=D(".1"),costs=True)
        r = proof530(inputs,p)[0]
        self.assertIs(r.state,RangeState385.MATCH)
        with localcontext() as ctx:
            ctx.prec=50
            self.assertEqual(r.private_stop,D(90)-D(".1")*r.private_atr)
            self.assertEqual(r.private_entry_factor,D("1.002")*D("1.001"))
            self.assertEqual(r.private_exit_factor,D(".997")*D(".998"))
            self.assertEqual(r.private_net_risk,D(99)*r.private_entry_factor-r.private_stop*r.private_exit_factor)
            self.assertEqual(r.private_net_reward,D(110)*r.private_exit_factor-D(99)*r.private_entry_factor)

    def test_policy_clock_strategy_and_atr(self):
        inputs,p = model531()
        self.assertIs(proof530(inputs,p,strategy=Strategy.SWING)[0].state,RangeState385.BLOCKED)
        late = replace(p.terms,known_at_utc=p.terms.known_at_utc+timedelta(seconds=1))
        self.assertIs(proof530(inputs,replace(p,terms=late))[0].state,RangeState385.BLOCKED)
        for value in (None,D(0)):
            with patch("swing_trading.b3_risk531.inspect_target_d1_atr",return_value=value):
                self.assertIs(proof530(inputs,p)[0].state,RangeState385.BLOCKED)

    def test_prior_and_missing_frozen_levels(self):
        inputs,p = model531(close=D(97))
        self.assertIs(proof530(inputs,p)[0].state,RangeState385.BLOCKED)
        inputs,p = model531()
        prior = proof530(inputs,p.prior)[0]
        for frozen in (None,replace(prior.private_range,lower=None),replace(prior.private_range,upper=None)):
            self.assertIs(_shape531(p.terms,replace(prior,private_range=frozen),D(99),D(4)).state,
                          RangeState385.BLOCKED)
        self.assertIs(_shape531(replace(p.terms,candidate_stop_buffer_atr=D(30)),prior,D(99),D(4)).state,
                      RangeState385.NONMATCH)

    def test_costs_can_remove_positive_gross_reward(self):
        inputs,p = model531()
        prior = proof530(inputs,p.prior)[0]
        expensive = replace(p.terms,buy_slippage_rate=D(".5"),candidate_min_net_rr=None)
        self.assertIs(_shape531(expensive,prior,D(99),D(4)).state,RangeState385.NONMATCH)

    def test_invalid_explicit_config(self):
        inputs,p = model531()
        for t in (replace(p.terms,atr_start=True),replace(p.terms,atr_stop=14),
                  replace(p.terms,policy_version=""),replace(p.terms,buy_fee_rate=D(1)),
                  replace(p.terms,sell_fee_rate=D(".6"),sell_tax_rate=D(".5")),
                  replace(p.terms,buy_slippage_rate=D("NaN")),replace(p.terms,sell_slippage_rate=D(-1)),
                  replace(p.terms,candidate_stop_buffer_atr=D(-1)),replace(p.terms,candidate_min_net_rr=D(0))):
            self.assertIsNone(run527(inputs,replace(p,terms=t))[0].private_preview)
