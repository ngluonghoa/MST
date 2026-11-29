"""§527 causal B3 lower boundary, both variants and strategies."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b3_range527 import B3RangePlan527, inspect_b3_range527_preview
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375, evaluate_baseline_preview
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_engine_range385 import model, plan
from test_causal_range_candidate384 import fixture
from test_causal_indicators import snap


def config527(**kw):
    p = plan()
    return replace(B3RangePlan527(p.range_slice, p.target_tf, p.target_index, p.candidate_k_near), **kw)


def run527(inputs, p=None, variant="B3/E_BOS_UP", strategy=Strategy.SHORT):
    p = config527() if p is None else p
    result = evaluate_baseline_preview(inputs, requests=(BaselinePreviewRequest375("B3", strategy, variant, p),))
    row = next(r for r in result.rows if r.decision.zone_id == "B3" and r.decision.strategy is strategy)
    safe = next(r for r in result.safe_phase_summary()["zones"] if r["zone_id"] == "B3" and r["strategy"] == strategy.value)
    return row, safe


class B3Range527Tests(unittest.TestCase):
    def test_both_variants_and_strategies(self):
        for variant in ("B3/E_FALSE_BREAK", "B3/E_BOS_UP"):
            for strategy in Strategy:
                row, safe = run527(model(), variant=variant, strategy=strategy)
                a, b = (x for _, x in row.private_preview.assessments)
                self.assertIs(a.state, RangeState385.MATCH)
                self.assertIs(b.state, RangeState385.MATCH)
                self.assertEqual(b.distance, D(".5"))
                self.assertIs(b.near_candidate, True)
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("90.5", json.dumps(safe))

    def test_explicit_near_threshold_and_edges(self):
        for k, expected in ((None, RangeState385.DISTANCE), (D(".125"), RangeState385.MATCH),
                            (D(".1249"), RangeState385.NONMATCH), (D(0), RangeState385.NONMATCH)):
            row, _ = run527(model(), config527(candidate_k_near=k))
            self.assertIs(row.private_preview.assessments[1][1].state, expected)

    def test_missing_and_wrong_source(self):
        for inputs, expected in ((model(missing=True), RangeState385.MISSING),
                                 (model(early=True), RangeState385.BLOCKED),
                                 (model(mixed=True), RangeState385.BLOCKED),
                                 (model(rows=()), RangeState385.MISSING)):
            a, b = (x for _, x in run527(inputs)[0].private_preview.assessments)
            self.assertIs(a.state, expected)
            self.assertIn(b.state, (RangeState385.MISSING, RangeState385.BLOCKED))

    def test_no_stale_daily_subset(self):
        p = config527()
        row, _ = run527(model(), replace(p, range_slice=replace(p.range_slice, stop=34)))
        self.assertIs(row.private_preview.assessments[0][1].state, RangeState385.BLOCKED)

    def test_bad_range_near_is_not_approved(self):
        for inputs, first, second in ((model(rows=fixture(upper="112")), RangeState385.NONMATCH, RangeState385.BLOCKED),
                                      (model(far=True), RangeState385.MATCH, RangeState385.NONMATCH)):
            a, b = (x for _, x in run527(inputs)[0].private_preview.assessments)
            self.assertIs(a.state, first)
            self.assertIs(b.state, second)

    def test_close_outside_original_range(self):
        rows = list(fixture())
        rows[32] = snap(replace(rows[32].selected, close=D(89), low=D(88)))
        a, b = (x for _, x in run527(model(rows=tuple(rows)))[0].private_preview.assessments)
        self.assertIs(a.state, RangeState385.NONMATCH)
        self.assertIs(b.state, RangeState385.BLOCKED)

    def test_invalid_config(self):
        p = config527()
        for bad in (replace(p, target_tf=Timeframe.H4), replace(p, target_index=True),
                    replace(p, candidate_k_near=D("NaN")), replace(p, range_slice=None),
                    replace(p, range_slice=replace(p.range_slice, stop=513))):
            self.assertIsNone(run527(model(), bad)[0].private_preview)
        with self.assertRaises(ValueError):
            inspect_b3_range527_preview(model(), strategy=Strategy.SHORT, variant_id="B3/BASE", plan=p)
