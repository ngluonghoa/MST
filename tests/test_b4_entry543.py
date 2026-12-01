"""§543 fictional B4 explicit no-chase and cost-adjusted R:R cap."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, ROUND_FLOOR, localcontext
import unittest

from swing_trading.b4_entry543 import B4EntryPlan543, B4EntryTerms543, _caps543
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_risk542 import fixture542, risk542
from test_b4_transition538 import evaluate


def fixture543(strategy=Strategy.SHORT, *, extension=D(100), **kw):
    inputs,p=fixture542(strategy,**kw)
    terms=B4EntryTerms543("fictional-entry-v1",p.terms.known_at_utc,extension)
    return inputs,B4EntryPlan543(p,terms)


class B4Entry543Tests(unittest.TestCase):
    def test_both_strategies_and_exact_cap(self):
        for strategy in Strategy:
            inputs,p=fixture543(strategy,k=D(2))
            r,s=risk542(inputs,p,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertEqual(r.private_pivot,D(26))
            self.assertEqual(r.private_rr_cap,D(27))
            self.assertEqual(r.private_max_entry,D(27))
            self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_no_default_or_chase(self):
        for ext,state in ((None,RangeState385.DISTANCE),(D(0),RangeState385.NONMATCH)):
            inputs,p=fixture543(extension=ext)
            self.assertIs(risk542(inputs,p)[0].state,state)

    def test_risk_required_and_cost_formula(self):
        inputs,p=fixture543(k=None)
        self.assertIs(risk542(inputs,p)[0].state,RangeState385.BLOCKED)
        inputs,p=fixture543(k=D(".5"),fee=D(".01"))
        r=risk542(inputs,p)[0]
        self.assertIs(r.state,RangeState385.MATCH)
        q=r.private_prior
        with localcontext() as ctx:
            ctx.prec=50
            ctx.rounding=ROUND_FLOOR
            k=p.prior.terms.candidate_min_net_rr
            expected=(q.private_target+k*q.private_stop)*q.private_exit_factor/((1+k)*q.private_entry_factor)
            self.assertEqual(r.private_rr_cap,expected)
            self.assertEqual(r.private_max_entry,min(expected,r.private_no_chase_cap))

    def test_policy_clock_and_config(self):
        inputs,p=fixture543()
        late=replace(p.terms,known_at_utc=p.terms.known_at_utc+timedelta(seconds=2))
        self.assertIs(risk542(inputs,replace(p,terms=late))[0].state,RangeState385.BLOCKED)
        for bad in (replace(p.terms,policy_version=""),replace(p.terms,candidate_max_extension_atr=D(-1))):
            _,s=evaluate(inputs,replace(p,terms=bad))
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))

    def test_missing_geometry_or_factors(self):
        inputs,p=fixture543()
        risk=risk542(inputs,p.prior)[0]
        for q in (replace(risk,private_reference=None),replace(risk,private_stop=None),
                  replace(risk,private_entry_factor=D(0)),replace(risk,private_exit_factor=None),
                  replace(risk,private_prior=replace(risk.private_prior,private_pivot=None))):
            self.assertIs(_caps543(p,q).state,RangeState385.BLOCKED)

    def test_missing_immutable_inputs_and_invalid_config(self):
        from swing_trading.b4_entry543 import _validate543, _entry543
        from unittest.mock import patch
        inputs, p = fixture543()
        risk = risk542(inputs, p.prior)[0]
        for plan in (replace(p, prior=None), replace(p, terms=None),
                     replace(p, terms=replace(p.terms, known_at_utc=p.terms.known_at_utc.replace(tzinfo=None))),
                     replace(p, terms=replace(p.terms, candidate_max_extension_atr=D("NaN")))):
            with self.assertRaises(ValueError):
                _validate543(plan)
        for field in ("private_reference", "private_target", "private_atr",
                      "private_entry_factor", "private_exit_factor"):
            self.assertIs(_caps543(p, replace(risk, **{field: None})).state, RangeState385.BLOCKED)
        for field in ("private_atr", "private_entry_factor", "private_exit_factor"):
            self.assertIs(_caps543(p, replace(risk, **{field: D(0)})).state, RangeState385.BLOCKED)
        with patch("swing_trading.b4_entry543.eligible516", return_value=None):
            self.assertEqual(_entry543(inputs, p, risk).reason, "RF_ENTRY_POLICY_OR_TARGET_NOT_CAUSAL")
        self.assertEqual(_entry543(inputs, p, replace(risk, state=RangeState385.BLOCKED)).reason,
                         "RF_RISK_NOT_MATCHED")
