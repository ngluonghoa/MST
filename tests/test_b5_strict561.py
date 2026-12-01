"""§561 fictional strict B5 evidence, no action authority."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from swing_trading.b5_strict561 import B5StrictPlan561, inspect_b5_strict561_preview
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeEnginePreview385, RangeState385
from test_b5_portfolio560 import fixture560
from test_b5_retest550 import evaluate550


class B5Strict561Tests(unittest.TestCase):
    def test_full_chain_both_strategies(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture560(strategy,failed=failed)
                a,safe=evaluate550(inputs,B5StrictPlan561(p),variant=variant,strategy=strategy)
                self.assertEqual(tuple(r.phase for r,_ in a),("R0","R_C","R_E","R_F"))
                self.assertTrue(all(x.candidate_evidence_complete for _,x in a))
                self.assertTrue(all(not x["action_eligible"] for x in safe["phases"]))
                self.assertNotIn("private_ingredient",json.dumps(safe))

    def setUp(self):
        self.inputs,self.p=fixture560()
        self.a=evaluate550(self.inputs,self.p)[0]

    def inspect(self,a):
        with patch("swing_trading.b5_strict561.inspect_b5_portfolio560_preview",
                   return_value=RangeEnginePreview385(tuple(a))):
            return inspect_b5_strict561_preview(self.inputs,strategy=Strategy.SHORT,
                variant_id="B5/E_RECLAIM",plan=B5StrictPlan561(self.p)).assessments

    def changed(self,i,**kw):
        a=list(self.a)
        a[i]=(a[i][0],replace(a[i][1],**kw))
        return self.inspect(a)

    def test_missing_and_bad_scope(self):
        for n in range(4):
            out=self.inspect(self.a[:n])
            self.assertEqual(len(out),4)
            self.assertTrue(all(x.state is RangeState385.MISSING for _,x in out[n:]))
        for a in (self.a[::-1],self.a+self.a[:1],
                  ((replace(self.a[0][0],zone_id="B1"),self.a[0][1]),)+self.a[1:]):
            with self.assertRaises(ValueError):
                self.inspect(a)

    def test_missing_prior_phase_evidence(self):
        for i,fields in ((0,("private_origin",)),
                         (1,("private_prior","private_pivot","private_sessions","private_target")),
                         (2,("private_prior","private_reclaim","private_event_id","private_known"))):
            for field in fields:
                out=self.changed(i,**{field:None})
                self.assertIs(out[i][1].state,RangeState385.MISSING)
                self.assertTrue(all(x.state is RangeState385.BLOCKED for _,x in out[i+1:]))

    def test_origin_nonmatch(self):
        out=self.changed(0,state=RangeState385.NONMATCH)
        self.assertIs(out[0][1].state,RangeState385.NONMATCH)
        self.assertTrue(all(x.state is RangeState385.BLOCKED for _,x in out[1:]))

    def test_execution_evidence_missing(self):
        proof=self.a[3][1]
        liq=proof.private_prior
        settle=liq.private_prior
        session=settle.private_prior
        for kw in (dict(private_portfolio=None),dict(private_prior=None),
                   dict(private_prior=replace(liq,private_liquidity=None)),
                   dict(private_prior=replace(liq,private_prior=replace(settle,private_settlement=None))),
                   dict(private_prior=replace(liq,private_prior=replace(settle,private_prior=replace(session,private_band=None)))),
                   dict(private_prior=replace(liq,private_prior=replace(settle,private_prior=replace(session,private_risk=None))))):
            self.assertIs(self.changed(3,**kw)[3][1].state,RangeState385.MISSING)
