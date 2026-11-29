"""§516 B2 explicit bullish context, only fictional bars."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest
from unittest.mock import patch

from swing_trading.b2_context516 import B2ContextPlan516, B2PivotPolicy516, B2TrendWindow516, B2SupportWindow516, rows516, history516, rising_pair516, trend516, _support516, B2ContextIngredient516, inspect_b2_context516_preview
from swing_trading.causal_structure_geometry import TiePolicy, StructureSide
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375, evaluate_baseline_preview
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b7_support_preview409 import model
from test_causal_indicators import make_bar, snap
from test_s2_rally449 import alter


def fixture(tf=Timeframe.H1, *, rising=True, anchor_close=D(13)):
    inputs = model()
    raw = inputs.snapshots_for(Timeframe.M15)[0].selected
    anchor = snap(replace(raw, open=anchor_close, close=anchor_close,
                          high=max(raw.high, anchor_close), low=min(raw.low, anchor_close)))
    start = anchor.market_bar_key.bar_start_utc
    daily = []
    for i in range(9):
        high = D(20 if i == 1 else (22 if rising else 18) if i == 5 else 15)
        low = D(7 if i == 3 else 9 if i == 7 else 11)
        daily.append(snap(make_bar(3000+i, start=start-timedelta(days=10-i),
                                   open_price=D(13), high=high, low=low, close=D(13))))
    hourly = []
    for i in range(7):
        begin = start-timedelta(hours=16-2*i)
        end = begin+timedelta(hours=1)
        row = make_bar(3100+i, timeframe=Timeframe.H1, start=begin,
                       open_price=D(13), high=D(15), low=D(10 if i == 3 else 12), close=D(13))
        rev = replace(row.observation_revision, first_known_time_utc=end,
                      retrieved_at_utc=end+timedelta(minutes=1))
        hourly.append(snap(replace(row, bar_end_utc=end, retrieved_at_utc=end+timedelta(minutes=1),
                                   verified_at_utc=end+timedelta(minutes=2), observation_revision=rev)))
    inputs = alter(alter(alter(inputs, Timeframe.D1, tuple(daily)), Timeframe.H1, tuple(hourly)),
                   Timeframe.M15, (anchor,))
    policy = B2PivotPolicy516(1, 1, TiePolicy.STRICT_V1)
    trend = B2TrendWindow516(0, 9, (1, 5), (3, 7), policy)
    support = B2SupportWindow516(tf, 0, 7 if tf is Timeframe.H1 else 9,
                                 3 if tf is Timeframe.H1 else 7, policy)
    return inputs, B2ContextPlan516(0, trend, support)


def run(inputs, p, strategy=Strategy.SHORT):
    result = evaluate_baseline_preview(inputs, requests=(BaselinePreviewRequest375("B2", strategy, "B2/BASE", p),))
    row = next(r for r in result.rows if r.decision.zone_id == "B2" and r.decision.strategy is strategy)
    safe = next(r for r in result.safe_phase_summary()["zones"] if r["zone_id"] == "B2" and r["strategy"] == strategy.value)
    return row, safe


class B2Context516Tests(unittest.TestCase):
    def test_both_support_frames_and_strategies(self):
        for tf in (Timeframe.H1, Timeframe.D1):
            for strategy in Strategy:
                inputs, p = fixture(tf)
                row, safe = run(inputs, p, strategy)
                route, proof = row.private_preview.assessments[0]
                self.assertIs(route.selected_frame, tf)
                self.assertIs(proof.state, S1State439.MATCH)
                self.assertEqual((proof.private_d1_hh, proof.private_d1_hl, proof.private_support),
                                 (D(22), D(9), D(10) if tf is Timeframe.H1 else D(9)))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_support", json.dumps(safe))

    def test_downtrend_or_critical_break(self):
        for kw in (dict(rising=False), dict(anchor_close=D(8))):
            inputs, p = fixture(**kw)
            self.assertIs(run(inputs, p)[0].private_preview.assessments[0][1].state, S1State439.NONMATCH)

    def test_no_silent_support_fallback(self):
        for tf in (Timeframe.H1, Timeframe.D1):
            inputs, p = fixture(tf)
            row, _ = run(alter(inputs, Timeframe.H1, ()), p)
            state = row.private_preview.assessments[0][1].state
            self.assertIs(state, S1State439.MISSING if tf is Timeframe.H1 else S1State439.MATCH)

    def test_missing_or_late_history(self):
        inputs, p = fixture()
        for tf in (Timeframe.D1, Timeframe.M15):
            row, _ = run(alter(inputs, tf, ()), p)
            self.assertIs(row.private_preview.assessments[0][1].state, S1State439.MISSING)
        rows = inputs.snapshots_for(Timeframe.H1)
        cutoff = inputs.snapshots_for(Timeframe.M15)[0].market_bar_key.bar_start_utc
        late = snap(replace(rows[-1].selected, verified_at_utc=cutoff+timedelta(minutes=1)))
        row, _ = run(alter(inputs, Timeframe.H1, rows[:-1]+(late,)), p)
        self.assertIs(row.private_preview.assessments[0][1].state, S1State439.BLOCKED)

    def test_stale_support_or_invalid_config(self):
        inputs, p = fixture()
        row, _ = run(inputs, replace(p, support=replace(p.support, stop=6)))
        self.assertIs(row.private_preview.assessments[0][1].state, S1State439.BLOCKED)
        for bad in (replace(p, anchor_index=True), replace(p, support=replace(p.support, timeframe=Timeframe.M15)),
                    replace(p, trend=replace(p.trend, high_indices=(True, 5)))):
            self.assertIsNone(run(inputs, bad)[0].private_preview)

    def test_support_close_break(self):
        inputs, p = fixture()
        rows = inputs.snapshots_for(Timeframe.H1)
        changed = snap(replace(rows[-1].selected, close=D(9), low=D(9)))
        row, _ = run(alter(inputs, Timeframe.H1, rows[:-1]+(changed,)), p)
        self.assertIs(row.private_preview.assessments[0][1].state, S1State439.NONMATCH)

    def test_invalid_windows_pairs_and_policies(self):
        inputs, p = fixture()
        for bad in (
            replace(p, trend=None), replace(p, support=None),
            replace(p, trend=replace(p.trend, start=True)),
            replace(p, trend=replace(p.trend, stop=513)),
            replace(p, trend=replace(p.trend, high_indices=(1,))),
            replace(p, trend=replace(p.trend, low_indices=(3, 9))),
            replace(p, trend=replace(p.trend, policy=None)),
            replace(p, trend=replace(p.trend, policy=replace(p.trend.policy, tie_policy="STRICT_V1"))),
            replace(p, trend=replace(p.trend, policy=replace(p.trend.policy, left_count=0))),
            replace(p, support=replace(p.support, start=7)),
            replace(p, support=replace(p.support, pivot_index=-1)),
        ):
            with self.subTest(plan=bad):
                self.assertIsNone(run(inputs, bad)[0].private_preview)
        with self.assertRaisesRegex(ValueError, "MST_516_EXACT_SCOPE"):
            inspect_b2_context516_preview(inputs, strategy=Strategy.SHORT, variant_id="B1/E_RECLAIM", plan=p)
        with self.assertRaisesRegex(ValueError, "MST_516_EXACT_TIMEFRAME"):
            rows516(inputs, object())

    def test_pivot_order_non_extrema_and_right_witness(self):
        inputs, p = fixture()
        daily = rows516(inputs, Timeframe.D1)
        cutoff = rows516(inputs, Timeframe.M15)[0].selected.market_bar_key.bar_start_utc
        for indices, side, expected in (
            ((1, 2), StructureSide.HIGH, S1State439.NONMATCH),
            ((0, 5), StructureSide.HIGH, S1State439.BLOCKED),
            ((2, 5), StructureSide.HIGH, S1State439.NONMATCH),
            ((1, 4), StructureSide.HIGH, S1State439.NONMATCH),
            ((3, 8), StructureSide.LOW, S1State439.BLOCKED),
        ):
            with self.subTest(indices=indices, side=side):
                _, state = rising_pair516(daily, indices, p.trend.policy, side, cutoff)
                self.assertIs(state, expected)
        bad = replace(p.trend, low_indices=(2, 3))
        self.assertEqual(trend516(daily, bad, cutoff).reason, "D1_PIVOTS_NOT_ALTERNATING")
        bad = replace(p.trend, low_indices=(2, 7))
        self.assertEqual(trend516(daily, bad, cutoff).reason, "D1_HIGHER_LOW_NOT_ESTABLISHED")

    def test_support_pivot_or_incomplete_trend_rejected(self):
        inputs, p = fixture()
        anchor = rows516(inputs, Timeframe.M15)[0].selected
        cutoff = anchor.market_bar_key.bar_start_utc
        trend = trend516(rows516(inputs, Timeframe.D1), p.trend, cutoff)
        for index in (0, 2):
            bad = replace(p.support, pivot_index=index)
            self.assertEqual(_support516(inputs, bad, anchor, trend).reason, "SUPPORT_PIVOT_NOT_ESTABLISHED")
        incomplete = replace(trend, private_d1_hl=None)
        self.assertIs(_support516(inputs, p.support, anchor, incomplete).state, S1State439.BLOCKED)
        high_floor = replace(trend, private_d1_hl=D(11))
        self.assertIs(_support516(inputs, p.support, anchor, high_floor).state, S1State439.NONMATCH)

    def test_missing_anchor_witness_is_blocked(self):
        inputs, p = fixture()
        with patch("swing_trading.b2_context516.eligible516", return_value=None):
            row, _ = run(inputs, p)
        self.assertEqual(row.private_preview.assessments[0][1].reason, "M15_ANCHOR_NOT_CAUSAL")
