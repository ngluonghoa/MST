"""§532 fictional B3 explicit no-chase and net-RR caps."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, ROUND_FLOOR, localcontext
import json
import unittest

from swing_trading.b3_entry532 import B3EntryPlan532, B3EntryTerms532, _caps532
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_risk531 import model531
from test_b3_confirm530 import proof530
from test_b3_range527 import run527


def model532(*, extension=D(100), **kw):
    inputs,p = model531(**kw)
    terms = B3EntryTerms532("fictional-entry-v1",p.terms.known_at_utc,extension)
    return inputs,B3EntryPlan532(p,terms)


class B3Entry532Tests(unittest.TestCase):
    def test_both_variants_frames_strategies_and_exact_cap(self):
        for variant in ("B3/E_BOS_UP", "B3/E_FALSE_BREAK"):
            for frame in (Timeframe.H1,Timeframe.D1):
                for strategy in Strategy:
                    inputs,p = model532(variant=variant,frame=frame,strategy=strategy,close=D(100))
                    row,safe = run527(inputs,p,variant,strategy)
                    r = row.private_preview.assessments[-1][1]
                    self.assertIs(r.state,RangeState385.MATCH)
                    self.assertEqual(r.private_pivot,D(97))
                    self.assertEqual(r.private_rr_cap,D(100))
                    self.assertGreater(r.private_no_chase_cap,D(100))
                    self.assertEqual(r.private_max_entry,D(100))
                    self.assertFalse(row.private_preview.action_eligible)
                    self.assertNotIn("private_max_entry",json.dumps(safe))

    def test_no_default_extension_and_no_chase(self):
        for ext,state in ((None,RangeState385.DISTANCE),(D(0),RangeState385.NONMATCH)):
            inputs,p = model532(extension=ext)
            self.assertIs(proof530(inputs,p)[0].state,state)

    def test_rr_predecessor_required(self):
        for k in (None,D(2)):
            inputs,p = model532(k=k)
            self.assertIs(proof530(inputs,p)[0].state,RangeState385.BLOCKED)

    def test_exact_cost_adjusted_cap(self):
        inputs,p = model532(costs=True,buffer=D(".1"),k=D(".5"))
        r = proof530(inputs,p)[0]
        self.assertIs(r.state,RangeState385.MATCH)
        q = r.private_prior
        with localcontext() as ctx:
            ctx.prec=50
            ctx.rounding=ROUND_FLOOR
            k=p.prior.terms.candidate_min_net_rr
            expected=(q.private_target+k*q.private_stop)*q.private_exit_factor/((1+k)*q.private_entry_factor)
            self.assertEqual(r.private_rr_cap,expected)
            self.assertEqual(r.private_max_entry,min(expected,r.private_no_chase_cap))

    def test_policy_clock_and_invalid_config(self):
        inputs,p = model532()
        late=replace(p.terms,known_at_utc=p.terms.known_at_utc+timedelta(seconds=1))
        self.assertIs(proof530(inputs,replace(p,terms=late))[0].state,RangeState385.BLOCKED)
        for q in (replace(p.terms,policy_version=""),replace(p.terms,candidate_max_extension_atr=D(-1)),
                  replace(p.terms,candidate_max_extension_atr=D("NaN"))):
            self.assertIsNone(run527(inputs,replace(p,terms=q))[0].private_preview)

    def test_missing_risk_geometry_or_factors(self):
        inputs,p=model532()
        risk=proof530(inputs,p.prior)[0]
        for q in (replace(risk,private_reference=None),replace(risk,private_stop=None),
                  replace(risk,private_atr=None),replace(risk,private_entry_factor=D(0)),
                  replace(risk,private_exit_factor=None),
                  replace(risk,private_prior=replace(risk.private_prior,private_pivot=None))):
            self.assertIs(_caps532(p,q).state,RangeState385.BLOCKED)
