"""§588 cumulative B8 candidate evidence, no executable action."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from swing_trading.b8_causal_execution579 import B8StrictPlan588, inspect_b8_strict588_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeEnginePreview385
from test_b8_portfolio587 import fixture587
from test_b8_base415 import run


class B8Strict588Tests(unittest.TestCase):
    def test_both_variants_frames_and_strategies(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            for strategy in Strategy:
                for tod in (False,True):
                    d,p,v=fixture587(tf,strategy,tod)
                    row,s=run(d,B8StrictPlan588(p),strategy=strategy,variant=v)
                    a=row.private_preview.assessments
                    self.assertEqual(tuple(r.phase for r,_ in a),("R0","R_C","R_E","R_F"))
                    self.assertTrue(all(x.candidate_evidence_complete for _,x in a),str(a))
                    self.assertTrue(all(not x["action_eligible"] for x in s["phases"]))
                    self.assertNotIn("private_ingredient",json.dumps(s))

    def test_missing_budget_evidence_and_wrong_route(self):
        d,p,v=fixture587()
        a=run(d,p,variant=v)[0].private_preview.assessments
        for q in (replace(a[-1][1],private_portfolio=None),replace(a[-1][1],private_prior=None)):
            with patch("swing_trading.b8_causal_execution579.inspect_b8_portfolio587_preview",
                       return_value=RangeEnginePreview385(a[:-1]+((a[-1][0],q),))):
                result=inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=B8StrictPlan588(p))
                self.assertFalse(result.assessments[-1][1].candidate_evidence_complete)
        with patch("swing_trading.b8_causal_execution579.inspect_b8_portfolio587_preview",
                   return_value=RangeEnginePreview385(a[::-1])):
            with self.assertRaises(ValueError):
                inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=B8StrictPlan588(p))
