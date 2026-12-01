"""§549 fictional exact B5 prior event candidate and independent variants."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b5_breakout549 import B5BreakoutPlan549
from swing_trading.contracts import Strategy
from swing_trading.engine import evaluate_baseline_preview
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_baseline_engine375 import request, row
from test_s6_breakout479 import fixture
from test_s2_rally449 import alter


def evaluate549(inputs, p, variant="B5/E_RECLAIM", strategy=Strategy.SHORT):
    result = evaluate_baseline_preview(inputs, requests=(
        request("B5", B5BreakoutPlan549(p), strategy=strategy, variant=variant),))
    preview = row(result, "B5", strategy).private_preview
    safe = next(x for x in result.safe_phase_summary()["zones"]
                if x["zone_id"] == "B5" and x["strategy"] == strategy.value)
    return preview.assessments[0][1], safe


class B5Breakout549Tests(unittest.TestCase):
    def test_exact_origin_both_frames_variants_strategies(self):
        for tf in (Timeframe.H1, Timeframe.D1):
            for variant in ("B5/E_RECLAIM", "B5/E_FAILED_BREAK"):
                for strategy in Strategy:
                    inputs, p = fixture(tf)
                    result, safe = evaluate549(inputs, p, variant, strategy)
                    self.assertIs(result.state, RangeState385.MATCH)
                    self.assertEqual(result.private_origin.private_pivot, D(15))
                    self.assertEqual(result.private_origin.private_event_id, p.event_id)
                    self.assertEqual(safe["status"], "UNVERIFIED")
                    self.assertFalse(safe["phases"][0]["action_eligible"])
                    self.assertEqual(safe["phases"][1]["ingredient_state"], "NOT_REQUESTED")
                    self.assertNotIn(p.event_id, json.dumps(safe))

    def test_exact_event_identity_and_pivot(self):
        inputs, p = fixture()
        for bad in (replace(p, event_id="wrong"), replace(p, revision_digest="wrong")):
            self.assertIs(evaluate549(inputs, bad)[0].state, RangeState385.BLOCKED)
        self.assertIs(evaluate549(inputs, replace(p, pivot_price=D(14)))[0].state, RangeState385.NONMATCH)

    def test_no_cross_or_unapproved_epsilon(self):
        for kw, state in ((dict(close=D(15)), RangeState385.NONMATCH),
                          (dict(epsilon=None), RangeState385.DISTANCE),
                          (dict(epsilon=D(10)), RangeState385.NONMATCH)):
            inputs, p = fixture(**kw)
            self.assertIs(evaluate549(inputs, p)[0].state, state)

    def test_missing_and_stale_d1(self):
        inputs, p = fixture(Timeframe.D1)
        self.assertIs(evaluate549(inputs, replace(p, atr_stop=p.atr_stop-1))[0].state, RangeState385.BLOCKED)
        rows = inputs.snapshots_for(p.timeframe)
        self.assertIs(evaluate549(alter(inputs, p.timeframe, rows[:-1]), p)[0].state, RangeState385.MISSING)

    def test_wrong_zone_is_rejected(self):
        inputs, p = fixture()
        with self.assertRaises(ValueError):
            evaluate_baseline_preview(inputs, requests=(request("S6", B5BreakoutPlan549(p)),))
