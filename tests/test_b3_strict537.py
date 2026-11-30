"""§537 strict evidence across all four B3 phases, fictional data only."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest
from unittest.mock import patch

from swing_trading.range_baseline_preview385 import RangeEnginePreview385
from swing_trading.b3_strict537 import B3StrictPlan537, inspect_b3_strict537_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_range527 import run527 as run
from test_b3_portfolio536 import model536


class B3Strict537Tests(unittest.TestCase):
    def test_full_chain_both_frames_and_strategies(self):
        for tf in (Timeframe.H1, Timeframe.D1):
            for strategy in Strategy:
                inputs, p = model536(tf, strategy)
                row, safe = run(inputs, B3StrictPlan537(p), strategy=strategy)
                self.assertEqual(tuple(r.phase for r, _ in row.private_preview.assessments),
                                 ("R0", "R_C", "R_E", "R_F"))
                self.assertTrue(all(x.candidate_evidence_complete for _, x in row.private_preview.assessments))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_ingredient", json.dumps(safe))

    def test_false_break_branch_is_distinct(self):
        inputs, p = model536(variant="B3/E_FALSE_BREAK")
        row, _ = run(inputs, B3StrictPlan537(p), variant="B3/E_FALSE_BREAK")
        self.assertTrue(all(x.candidate_evidence_complete for _, x in row.private_preview.assessments))
        a = row.private_preview.assessments
        with patch("swing_trading.b3_strict537.inspect_b3_portfolio536_preview",
                   return_value=RangeEnginePreview385(a)):
            with self.assertRaises(ValueError):
                inspect_b3_strict537_preview(inputs, strategy=Strategy.SHORT,
                    variant_id="B3/E_BOS_UP", plan=B3StrictPlan537(p))

    def setUp(self):
        self.inputs, self.p = model536()
        self.a = run(self.inputs, self.p)[0].private_preview.assessments

    def inspect(self, a):
        with patch("swing_trading.b3_strict537.inspect_b3_portfolio536_preview",
                   return_value=RangeEnginePreview385(tuple(a))):
            return inspect_b3_strict537_preview(self.inputs, strategy=Strategy.SHORT,
                                               variant_id="B3/E_BOS_UP", plan=B3StrictPlan537(self.p))

    def changed(self, i, **kw):
        a = list(self.a)
        a[i] = (a[i][0], replace(a[i][1], **kw))
        return self.inspect(a).assessments

    def test_missing_phases_are_explicit(self):
        for n in range(4):
            out = self.inspect(self.a[:n]).assessments
            self.assertEqual(len(out), 4)
            self.assertTrue(all(x.state is RangeState385.MISSING for _, x in out[n:]))

    def test_invalid_plan_variant_order_and_route(self):
        for plan, variant in ((self.p, "B3/E_BOS_UP"), (B3StrictPlan537(None), "B3/E_BOS_UP"),
                              (B3StrictPlan537(self.p), "B1/BASE")):
            with self.assertRaises(ValueError):
                inspect_b3_strict537_preview(self.inputs, strategy=Strategy.SHORT,
                                             variant_id=variant, plan=plan)
        for a in (self.a[::-1], self.a + self.a[:1],
                  ((replace(self.a[0][0], zone_id="B1"), self.a[0][1]),)+self.a[1:],
                  ((replace(self.a[0][0], strategy=Strategy.SWING), self.a[0][1]),)+self.a[1:],
                  ((replace(self.a[0][0], variant_id="B2/OTHER"), self.a[0][1]),)+self.a[1:]):
            with self.assertRaises(ValueError):
                self.inspect(a)

    def test_origin_nonmatch_blocks_descendants(self):
        out = self.changed(0, state=RangeState385.NONMATCH)
        self.assertIs(out[0][1].state, RangeState385.NONMATCH)
        self.assertTrue(all(x.state is RangeState385.BLOCKED for _, x in out[1:]))

    def test_missing_origin_pullback_early_fields(self):
        for i, fields in ((0, ("private_range",)),
                          (1, ("private_range", "distance", "near_candidate")),
                          (2, ("private_prior", "private_range", "private_micro_high",
                               "private_event_id", "private_event_revision", "private_early_known"))):
            for field in fields:
                out = self.changed(i, **{field: None})
                self.assertIs(out[i][1].state, RangeState385.MISSING)
                self.assertTrue(all(x.state is RangeState385.BLOCKED for _, x in out[i+1:]))

    def test_cross_chain_origin_rejected(self):
        out = self.changed(0, private_range=replace(self.a[0][1].private_range, lower=D("89")))
        self.assertIs(out[0][1].state, RangeState385.MATCH)
        self.assertIs(out[1][1].state, RangeState385.MISSING)

    def assert_rf_missing(self, **kw):
        self.assertIs(self.changed(3, **kw)[3][1].state, RangeState385.MISSING)

    def test_budget_liquidity_settlement_missing_or_nonmatch(self):
        rf = self.a[3][1]
        liq = rf.private_prior
        settled = liq.private_prior
        for budget in (None, replace(rf.private_portfolio, candidate_match=False)):
            self.assert_rf_missing(private_portfolio=budget)
        for altered in (None, replace(liq, state=RangeState385.NONMATCH),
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
                        replace(session, private_risk=replace(session.private_risk, private_reference=D("98"))),
                        replace(session, private_prior=replace(entry, private_max_entry=None)),
                        replace(session, private_prior=replace(entry, private_prior=None)),
                        replace(session, private_prior=replace(entry, private_prior=replace(risk, private_stop=None))),
                        replace(session, private_prior=replace(entry, private_prior=replace(risk, private_prior=None))),
                        replace(session, private_prior=replace(entry, private_prior=replace(risk, private_prior=
                                replace(risk.private_prior, private_pivot=None))))):
            self.assert_rf_missing(private_prior=replace(liq, private_prior=replace(settled, private_prior=altered)))
