"""§526 strict evidence across all four B2 phases, fictional data only."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest
from unittest.mock import patch

from swing_trading.b2_context516 import B2Preview516
from swing_trading.b2_strict526 import B2StrictPlan526, inspect_b2_strict526_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_portfolio525 import model525


class B2Strict526Tests(unittest.TestCase):
    def test_full_chain_both_frames_and_strategies(self):
        for tf in (Timeframe.H1, Timeframe.M15):
            for strategy in Strategy:
                inputs, p = model525(tf, strategy)
                row, safe = run(inputs, B2StrictPlan526(p), strategy)
                self.assertEqual(tuple(r.phase for r, _ in row.private_preview.assessments),
                                 ("R0", "R_C", "R_E", "R_F"))
                self.assertTrue(all(x.candidate_evidence_complete for _, x in row.private_preview.assessments))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_ingredient", json.dumps(safe))

    def setUp(self):
        self.inputs, self.p = model525()
        self.a = run(self.inputs, self.p)[0].private_preview.assessments

    def inspect(self, a):
        with patch("swing_trading.b2_strict526.inspect_b2_portfolio525_preview",
                   return_value=B2Preview516(tuple(a))):
            return inspect_b2_strict526_preview(self.inputs, strategy=Strategy.SHORT,
                                               variant_id="B2/BASE", plan=B2StrictPlan526(self.p))

    def changed(self, i, **kw):
        a = list(self.a)
        a[i] = (a[i][0], replace(a[i][1], **kw))
        return self.inspect(a).assessments

    def test_missing_phases_are_explicit(self):
        for n in range(4):
            out = self.inspect(self.a[:n]).assessments
            self.assertEqual(len(out), 4)
            self.assertTrue(all(x.state is S1State439.MISSING for _, x in out[n:]))

    def test_invalid_plan_variant_order_and_route(self):
        for plan, variant in ((self.p, "B2/BASE"), (B2StrictPlan526(None), "B2/BASE"),
                              (B2StrictPlan526(self.p), "B1/BASE")):
            with self.assertRaises(ValueError):
                inspect_b2_strict526_preview(self.inputs, strategy=Strategy.SHORT,
                                             variant_id=variant, plan=plan)
        for a in (self.a[::-1], self.a + self.a[:1],
                  ((replace(self.a[0][0], zone_id="B1"), self.a[0][1]),)+self.a[1:],
                  ((replace(self.a[0][0], strategy=Strategy.SWING), self.a[0][1]),)+self.a[1:],
                  ((replace(self.a[0][0], variant_id="B2/OTHER"), self.a[0][1]),)+self.a[1:]):
            with self.assertRaises(ValueError):
                self.inspect(a)

    def test_origin_nonmatch_blocks_descendants(self):
        out = self.changed(0, state=S1State439.NONMATCH)
        self.assertIs(out[0][1].state, S1State439.NONMATCH)
        self.assertTrue(all(x.state is S1State439.BLOCKED for _, x in out[1:]))

    def test_missing_origin_pullback_early_fields(self):
        for i, fields in ((0, ("private_support", "private_d1_hh", "private_d1_hl")),
                          (1, ("private_context", "private_atr", "private_distance")),
                          (2, ("private_prior", "private_hl", "private_reclaim_level",
                               "private_event_id", "private_early_known"))):
            for field in fields:
                out = self.changed(i, **{field: None})
                self.assertIs(out[i][1].state, S1State439.MISSING)
                self.assertTrue(all(x.state is S1State439.BLOCKED for _, x in out[i+1:]))

    def test_cross_chain_origin_rejected(self):
        out = self.changed(0, private_support=D("99"))
        self.assertIs(out[0][1].state, S1State439.MATCH)
        self.assertIs(out[1][1].state, S1State439.MISSING)

    def assert_rf_missing(self, **kw):
        self.assertIs(self.changed(3, **kw)[3][1].state, S1State439.MISSING)

    def test_budget_liquidity_settlement_missing_or_nonmatch(self):
        rf = self.a[3][1]
        liq = rf.private_prior
        settled = liq.private_prior
        for budget in (None, replace(rf.private_portfolio, candidate_match=False)):
            self.assert_rf_missing(private_portfolio=budget)
        for altered in (None, replace(liq, state=S1State439.NONMATCH),
                        replace(liq, private_liquidity=None),
                        replace(liq, private_liquidity=replace(liq.private_liquidity, candidate_match=False)),
                        replace(liq, private_prior=None),
                        replace(liq, private_prior=replace(settled, private_settlement=None)),
                        replace(liq, private_prior=replace(settled, private_settlement=
                                replace(settled.private_settlement, candidate_match=False)))):
            self.assert_rf_missing(private_prior=altered)

    def test_session_entry_risk_and_candidate_missing(self):
        liq = self.a[3][1].private_prior
        settled = liq.private_prior
        session = settled.private_prior
        entry = session.private_prior
        risk = entry.private_prior
        for altered in (None, replace(session, private_prior=None), replace(session, private_risk=None),
                        replace(session, private_band=None),
                        replace(session, private_band=replace(session.private_band, candidate_match=False)),
                        replace(session, private_candidate=None),
                        replace(session, private_risk=replace(session.private_risk, private_reference=D("99"))),
                        replace(session, private_prior=replace(entry, private_max_entry=None)),
                        replace(session, private_prior=replace(entry, private_prior=None)),
                        replace(session, private_prior=replace(entry, private_prior=replace(risk, private_stop=None))),
                        replace(session, private_prior=replace(entry, private_prior=replace(risk, private_prior=None))),
                        replace(session, private_prior=replace(entry, private_prior=replace(risk, private_prior=
                                replace(risk.private_prior, private_pivot=None))))):
            self.assert_rf_missing(private_prior=replace(liq, private_prior=replace(settled, private_prior=altered)))
