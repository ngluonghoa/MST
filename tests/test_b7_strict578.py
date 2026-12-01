"""§578 strict B7 SHORT candidate only; SWING evaluated independently."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from swing_trading.b7_strict578 import B7StrictPlan578,inspect_b7_strict578_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeEnginePreview385,RangeState385
from test_b7_portfolio577 import fixture577
from test_b7_support_preview409 import run


class B7Strict578Tests(unittest.TestCase):
    def test_both_variants_frames_and_independent_strategy_scope(self):
        for choch in (False,True):
            for tf in (Timeframe.M15,Timeframe.H1):
                for strategy in Strategy:
                    data,p,v=fixture577(choch=choch,tf=tf,strategy=strategy)
                    row,s=run(data,B7StrictPlan578(p),strategy=strategy,variant=v)
                    a=row.private_preview.assessments
                    self.assertEqual(tuple(r.phase for r,_ in a),("R0","R_C","R_E","R_F"))
                    self.assertTrue(all(x.candidate_evidence_complete for _,x in a[:3]))
                    self.assertEqual(a[-1][1].candidate_evidence_complete,strategy is Strategy.SHORT)
                    if strategy is Strategy.SWING:
                        self.assertEqual(a[-1][1].reason,"B7_SHORT_ONLY_CANDIDATE_SCOPE")
                    self.assertTrue(all(not x["action_eligible"] for x in s["phases"]))
                    self.assertNotIn("private_ingredient",json.dumps(s))

    def setUp(self):
        self.data,self.p,self.v=fixture577()
        self.a=run(self.data,self.p,variant=self.v)[0].private_preview.assessments

    def inspect(self,a):
        with patch("swing_trading.b7_strict578.inspect_b7_portfolio577_preview",
                   return_value=RangeEnginePreview385(tuple(a))):
            return inspect_b7_strict578_preview(self.data,strategy=Strategy.SHORT,
                    variant_id=self.v,plan=B7StrictPlan578(self.p)).assessments

    def test_missing_phase_and_wrong_route(self):
        for a in (self.a[::-1],self.a+self.a[:1],
                  ((replace(self.a[0][0],zone_id="B5"),self.a[0][1]),)+self.a[1:]):
            with self.assertRaises(ValueError):
                self.inspect(a)
        for i in range(4):
            a=self.inspect(self.a[:i]+self.a[i+1:])
            self.assertIs(a[i][1].state,RangeState385.MISSING)
            self.assertFalse(any(x.candidate_evidence_complete for _,x in a[i:]))

    def test_unbound_support_and_early(self):
        for i,kw in ((1,dict(near_candidate=False)),(2,dict(reason="wrong"))):
            a=list(self.a)
            a[i]=(a[i][0],replace(a[i][1],**kw))
            result=self.inspect(a)
            self.assertIs(result[i][1].state,RangeState385.MISSING)
            self.assertFalse(result[-1][1].candidate_evidence_complete)

    def test_execution_proof_missing(self):
        p=self.a[-1][1]
        for q in (replace(p,private_portfolio=None),replace(p,private_prior=None),
                  replace(p,private_prior=replace(p.private_prior,private_liquidity=None))):
            a=self.inspect(self.a[:-1]+((self.a[-1][0],q),))
            self.assertFalse(a[-1][1].candidate_evidence_complete)
            self.assertIn(a[-1][1].state,(RangeState385.BLOCKED,RangeState385.MISSING))

    def test_exact_configuration(self):
        for p in (B7StrictPlan578(None),None):
            with self.assertRaises(ValueError):
                inspect_b7_strict578_preview(self.data,strategy=Strategy.SHORT,variant_id=self.v,plan=p)
        with self.assertRaises(ValueError):
            inspect_b7_strict578_preview(self.data,strategy=Strategy.SHORT,variant_id="B7/UNKNOWN",plan=B7StrictPlan578(self.p))
