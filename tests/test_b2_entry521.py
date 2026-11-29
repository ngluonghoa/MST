"""§521 fictional no-chase and max-entry, never order eligibility."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest

from swing_trading.b2_entry521 import B2EntryPlan521, B2EntryTerms521, _caps521
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_risk520 import model520


def model521(tf=Timeframe.M15, strategy=Strategy.SHORT, *, extension=D(2), k=D("0.4")):
    inputs,p = model520(tf,strategy,k=k)
    return inputs,B2EntryPlan521(p,B2EntryTerms521("fictional-entry-v1",p.terms.known_at_utc,extension))


class B2Entry521Tests(unittest.TestCase):
    def test_both_frames_and_strategies(self):
        for tf in (Timeframe.M15,Timeframe.H1):
            for strategy in Strategy:
                inputs,p = model521(tf,strategy)
                row,safe = run(inputs,p,strategy)
                r = row.private_preview.assessments[-1][1]
                self.assertIs(r.state,S1State439.MATCH)
                self.assertEqual(r.private_pivot,D(16))
                self.assertEqual(r.private_max_entry,min(r.private_no_chase_cap,r.private_rr_cap))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_max_entry",json.dumps(safe))

    def test_cost_adjusted_rr_cap(self):
        inputs,p = model521()
        r = run(inputs,p)[0].private_preview.assessments[-1][1]
        risk,k = r.private_prior,p.prior.terms.candidate_min_net_rr
        with localcontext() as ctx:
            ctx.prec = 50
            net_risk = r.private_rr_cap*risk.private_entry_factor-risk.private_stop*risk.private_exit_factor
            net_reward = risk.private_target*risk.private_exit_factor-r.private_rr_cap*risk.private_entry_factor
            self.assertLessEqual(abs(net_reward-k*net_risk),D("1e-45"))

    def test_no_chase_and_missing_threshold(self):
        for k,state in ((D(0),S1State439.NONMATCH),(None,S1State439.DISTANCE)):
            inputs,p = model521(extension=k)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,state)

    def test_prior_gate(self):
        for k in (None,D(10)):
            inputs,p = model521(k=k)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)

    def test_policy_clock_and_invalid_config(self):
        inputs,p = model521()
        late = replace(p.terms,known_at_utc=p.prior.prior.event_known_at_utc+timedelta(seconds=1))
        self.assertIs(run(inputs,replace(p,terms=late))[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        for t in (replace(p.terms,policy_version=""),replace(p.terms,candidate_max_extension_atr=D(-1)),
                  replace(p.terms,candidate_max_extension_atr=D("NaN")),replace(p.terms,known_at_utc=None)):
            self.assertIsNone(run(inputs,replace(p,terms=t))[0].private_preview)

    def test_incomplete_risk_proof(self):
        inputs,p = model521()
        risk = run(inputs,p.prior)[0].private_preview.assessments[-1][1]
        for r in (replace(risk,private_stop=None),replace(risk,private_entry_factor=None),
                  replace(risk,private_atr=D(0)),replace(risk,private_prior=replace(risk.private_prior,private_pivot=None))):
            self.assertIs(_caps521(p,r).state,S1State439.BLOCKED)
