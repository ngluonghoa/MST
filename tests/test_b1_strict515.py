"""§515 strict fictional B1 evidence chain, never trade authority."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest
from unittest.mock import patch

from swing_trading.b1_decline499 import B1Preview499
from swing_trading.b1_strict515 import B1StrictPlan515, _phase_complete515, _strict515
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

    def test_origin_and_early_require_actual_evidence(self):
        for early in ("B1/E_RECLAIM", "B1/E_BOS_UP"):
            inputs, p = model(early)
            a, _ = proof(inputs, p, early)
            origin, support, event, _ = (v for _, v in a)
            bottom = origin.private_bottom
            corrupt = (
                ("R0", replace(origin, private_market_return=None)),
                ("R0", replace(origin, private_bottom=None)),
                ("R0", replace(origin, private_bottom=replace(bottom, private_support=None))),
                ("R0", replace(origin, private_bottom=replace(bottom, private_atr=None))),
                ("R0", replace(origin, private_bottom=replace(bottom, private_decline=None))),
                ("R_C", replace(support, private_distance=None)),
                ("R_C", replace(support, private_bottom=None)),
                ("R_C", origin),
                ("R_E", replace(event, private_event_id=None)),
                ("R_E", origin),
            )
            for phase, item in corrupt:
                with self.subTest(early=early, phase=phase, item=type(item).__name__):
                    self.assertFalse(_phase_complete515(phase, item, early, False))
                    self.assertIs(_strict515(phase, item, True, early, False).state, S1State439.MISSING)

    def test_execution_chain_rejects_missing_or_nonmatching_components(self):
        inputs, p = model()
        a, _ = proof(inputs, p)
        rf = a[-1][1]
        liquid = rf.private_prior
        settled = liquid.private_prior
        session = settled.private_prior
        entry = session.private_prior
        risk = entry.private_prior

        def with_session(s):
            return replace(rf, private_prior=replace(liquid, private_prior=replace(settled, private_prior=s)))

        corrupt = [
            replace(rf, private_portfolio=None),
            replace(rf, private_portfolio=replace(rf.private_portfolio, candidate_match=False)),
            replace(rf, private_prior=None),
            replace(rf, private_prior=replace(liquid, private_liquidity=None)),
            replace(rf, private_prior=replace(liquid, private_liquidity=replace(liquid.private_liquidity, candidate_match=False))),
            replace(rf, private_prior=replace(liquid, private_prior=None)),
            replace(rf, private_prior=replace(liquid, private_prior=replace(settled, private_settlement=None))),
            replace(rf, private_prior=replace(liquid, private_prior=replace(settled, private_settlement=replace(settled.private_settlement, candidate_match=False)))),
            with_session(None),
            with_session(replace(session, private_band=None)),
            with_session(replace(session, private_band=replace(session.private_band, candidate_match=False))),
            with_session(replace(session, private_candidate=None)),
            with_session(replace(session, private_risk=None)),
            with_session(replace(session, private_risk=replace(session.private_risk, private_net_risk=None))),
            with_session(replace(session, private_prior=None)),
            with_session(replace(session, private_prior=replace(entry, private_max_entry=None))),
            with_session(replace(session, private_prior=replace(entry, private_prior=None))),
            with_session(replace(session, private_prior=replace(entry, private_prior=replace(risk, private_net_rr=None)))),
        ]
        for i, item in enumerate(corrupt):
            with self.subTest(case=i):
                self.assertIs(_strict515("R_F", item, True, "B1/E_RECLAIM", False).state, S1State439.MISSING)

    def test_signal_chain_rejects_missing_market_volume_and_geometry(self):
        for major in (False, True):
            inputs, p = model("B1/E_RECLAIM", major)
            a, _ = proof(inputs, p, MAJOR if major else "B1/E_RECLAIM")
            rf = a[-1][1]
            liquid = rf.private_prior
            settled = liquid.private_prior
            session = settled.private_prior
            entry = session.private_prior
            risk = entry.private_prior
            origin = risk.private_prior
            signal = origin.private_rf if major else origin
            volume = signal.private_volume

            def with_origin(o):
                rr = replace(risk, private_prior=o)
                ss = replace(session, private_prior=replace(entry, private_prior=rr))
                return replace(rf, private_prior=replace(liquid, private_prior=replace(settled, private_prior=ss)))

            bad = [
                None,
                replace(signal, private_market=None),
                replace(signal, private_market=replace(signal.private_market, private_market_return=None)),
                replace(signal, private_volume=None),
                replace(signal, private_volume=replace(volume, private_rvol=None)),
                replace(signal, private_volume=replace(volume, private_geometry=None)),
                replace(signal, private_volume=replace(volume, private_geometry=replace(volume.private_geometry, private_event_id=None))),
            ]
            origins = [replace(origin, private_rf=b) if major else b for b in bad]
            if major:
                origins.extend((None, replace(origin, private_weekly_floor=None)))
            for i, o in enumerate(origins):
                with self.subTest(major=major, case=i):
                    self.assertIs(_strict515("R_F", with_origin(o), True, "B1/E_RECLAIM", major).state, S1State439.MISSING)

    def test_reordered_phase_prefix_rejected(self):
        inputs, p = model()
        a, _ = proof(inputs, p)
        with patch("swing_trading.b1_strict515.inspect_b1_portfolio514_preview",
                   return_value=B1Preview499((a[1], a[0])+a[2:])):
            row, _ = run(inputs, B1StrictPlan515(p))
        self.assertIsNone(row.private_preview)
