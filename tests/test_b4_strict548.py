"""§548 strict B4 phase evidence, fictional data only."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from swing_trading.b4_strict548 import B4StrictPlan548, inspect_b4_strict548_preview
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeEnginePreview385, RangeState385
from test_b4_portfolio547 import fixture547
from test_b4_transition538 import evaluate


class B4Strict548Tests(unittest.TestCase):
    def test_full_chain_strategies(self):
        for strategy in Strategy:
            inputs,p=fixture547(strategy)
            row,safe=evaluate(inputs,B4StrictPlan548(p),strategy)
            self.assertEqual(tuple(r.phase for r,_ in row.private_preview.assessments),
                             ("R0","R_C","R_E","R_F"))
            self.assertTrue(all(x.candidate_evidence_complete for _,x in row.private_preview.assessments))
            self.assertFalse(row.private_preview.action_eligible)
            self.assertNotIn("private_ingredient",json.dumps(safe))

    def setUp(self):
        self.inputs,self.p=fixture547()
        self.a=evaluate(self.inputs,self.p)[0].private_preview.assessments

    def inspect(self,a):
        with patch("swing_trading.b4_strict548.inspect_b4_portfolio547_preview",
                   return_value=RangeEnginePreview385(tuple(a))):
            return inspect_b4_strict548_preview(self.inputs,strategy=Strategy.SHORT,
                variant_id="B4/BASE",plan=B4StrictPlan548(self.p)).assessments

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

    def test_missing_origin_pullback_early_fields(self):
        for i,fields in ((0,("private_prior_bottom","private_prior_lh","private_event_id","private_event_known")),
                         (1,("private_prior","private_pullback_high","private_pullback_low","private_witness_known")),
                         (2,("private_prior","private_hl","private_reclaim","private_event_id","private_known"))):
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
