"""§515 strict fictional B1 evidence chain, never trade authority."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest
from unittest.mock import patch

from swing_trading.b1_decline499 import B1Preview499
from swing_trading.b1_strict515 import B1StrictPlan515
from swing_trading.contracts import Strategy
from swing_trading.s1_context_preview439 import S1State439
from swing_trading.unified_mode459 import EngineMode
from test_b1_portfolio514 import model
from test_b1_major508 import MAJOR
from test_b1_market506 import proof
from test_b1_decline499 import run


class B1Strict515Tests(unittest.TestCase):
    def test_full_chain_variants_and_modes(self):
        for early in ("B1/E_RECLAIM", "B1/E_BOS_UP"):
            for major in (False, True):
                for strategy in Strategy:
                    inputs, p = model(early, major, strategy)
                    for mode in (EngineMode.RESEARCH, EngineMode.VALIDATION):
                        a, safe = proof(inputs, B1StrictPlan515(p), MAJOR if major else early, strategy, mode)
                        self.assertEqual(tuple(r.phase for r, _ in a), ("R0", "R_C", "R_E", "R_F"))
                        self.assertTrue(all(x.candidate_evidence_complete for _, x in a))
                        self.assertFalse(safe["publication_allowed"])
                        self.assertFalse(safe["production_qualified"])
                        self.assertNotIn("private_ingredient", json.dumps(safe))

    def test_portfolio_nonmatch_does_not_complete(self):
        inputs, p = model(available_cash=D(0))
        a, _ = proof(inputs, B1StrictPlan515(p))
        self.assertTrue(all(x.candidate_evidence_complete for _, x in a[:-1]))
        self.assertIs(a[-1][1].state, S1State439.NONMATCH)
        self.assertFalse(a[-1][1].candidate_evidence_complete)

    def test_missing_prior_phase_explicit(self):
        inputs, p = model()
        a, _ = proof(inputs, p)
        with patch("swing_trading.b1_strict515.inspect_b1_portfolio514_preview",
                   return_value=B1Preview499(a[:1])):
            strict, _ = proof(inputs, B1StrictPlan515(p))
        self.assertTrue(strict[0][1].candidate_evidence_complete)
        self.assertTrue(all(x.state is S1State439.MISSING and not x.candidate_evidence_complete
                            for _, x in strict[1:]))

    def test_forged_final_match_requires_real_portfolio(self):
        inputs, p = model()
        a, _ = proof(inputs, p)
        forged = a[:-1]+((a[-1][0], a[-1][1].private_prior),)
        with patch("swing_trading.b1_strict515.inspect_b1_portfolio514_preview",
                   return_value=B1Preview499(forged)):
            strict, _ = proof(inputs, B1StrictPlan515(p))
        self.assertIs(strict[-1][1].state, S1State439.MISSING)
        self.assertFalse(strict[-1][1].candidate_evidence_complete)

    def test_prior_nonmatch_blocks_later_match(self):
        inputs, p = model()
        a, _ = proof(inputs, p)
        forged = ((a[0][0], replace(a[0][1], state=S1State439.NONMATCH)),)+a[1:]
        with patch("swing_trading.b1_strict515.inspect_b1_portfolio514_preview",
                   return_value=B1Preview499(forged)):
            strict, _ = proof(inputs, B1StrictPlan515(p))
        self.assertIs(strict[0][1].state, S1State439.NONMATCH)
        self.assertTrue(all(x.state is S1State439.BLOCKED for _, x in strict[1:]))

    def test_wrong_route_or_plan_rejected(self):
        inputs, p = model()
        a, _ = proof(inputs, p)
        wrong = ((replace(a[0][0], zone_id="B2"), a[0][1]),)+a[1:]
        with patch("swing_trading.b1_strict515.inspect_b1_portfolio514_preview",
                   return_value=B1Preview499(wrong)):
            row, _ = run(inputs, B1StrictPlan515(p))
        self.assertIsNone(row.private_preview)
        row, _ = run(inputs, B1StrictPlan515(p.prior))
        self.assertIsNone(row.private_preview)
