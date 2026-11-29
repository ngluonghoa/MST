"""§530 synthetic later B3 confirmation for both early variants."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b3_confirm530 import B3ConfirmPlan530
from swing_trading.b3_false_break528 import B3FalseBreakPlan528
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_bos_up529 import model529
from test_b3_false_break528 import model528
from test_b3_range527 import run527
from test_causal_indicators import make_bar, snap
from test_s2_rally449 import alter


def _bar530(i, frame, start, close, high):
    bar = make_bar(i, timeframe=frame, start=start, open_price=close,
                   high=high, low=min(close, D(91)), close=close)
    if frame is Timeframe.H1:
        end = start+timedelta(hours=1)
        revision = replace(bar.observation_revision, first_known_time_utc=end,
                           retrieved_at_utc=end+timedelta(minutes=1))
        bar = replace(bar, bar_end_utc=end, observation_revision=revision,
                      retrieved_at_utc=revision.retrieved_at_utc, verified_at_utc=end+timedelta(minutes=2))
    return snap(bar)


def model530(*, variant="B3/E_BOS_UP", frame=Timeframe.H1, target_close=D(99),
             prior_close=D(95), epsilon=D(".25"), missing=False, daily_close=None):
    inputs, early = model528() if variant == "B3/E_FALSE_BREAK" else model529()
    if type(early) is B3FalseBreakPlan528:
        origin = inputs.snapshots_for(early.context.target_tf)[early.reclaim_index].selected
    else:
        origin = inputs.snapshots_for(Timeframe.M15)[early.target_index].selected
    early = replace(early, expires_at_utc=origin.verified_at_utc+timedelta(days=10))
    start = origin.verified_at_utc+timedelta(minutes=1)
    if daily_close is not None:
        daily = inputs.snapshots_for(Timeframe.D1)
        extra = _bar530(5399, Timeframe.D1, start, daily_close, max(D(100), daily_close))
        inputs = alter(inputs, Timeframe.D1, daily+(extra,))
        start = extra.selected.verified_at_utc+timedelta(minutes=1)
    original = inputs.snapshots_for(frame)
    cadence = timedelta(days=1) if frame is Timeframe.D1 else timedelta(minutes=75)
    candles = ((D(95), D(96)), (D(96), D(97)), (D(95), D(96)),
               (prior_close, max(D(96), prior_close)), (target_close, max(D(99), target_close)))
    path = tuple(_bar530(5300+i, frame, start+i*cadence, c, h) for i,(c,h) in enumerate(candles))
    target = path[-1].selected
    d1_stop = len(inputs.snapshots_for(Timeframe.D1)) + (4 if frame is Timeframe.D1 else 0)
    inputs = alter(inputs, frame, original+(path[:-1] if missing else path))
    plan = B3ConfirmPlan530(early, frame, len(original), len(original)+4, 1, 1, 1,
        TiePolicy.STRICT_V1, d1_stop, target.source_event_ids[0],
        target.observation_revision.source_revision_or_payload_digest,
        target.verified_at_utc, epsilon)
    return inputs, plan


def proof530(inputs, plan, variant="B3/E_BOS_UP", strategy=Strategy.SHORT):
    row, safe = run527(inputs, plan, variant=variant, strategy=strategy)
    return row.private_preview.assessments[-1][1], safe


class B3Confirm530Tests(unittest.TestCase):
    def test_both_variants_frames_strategies(self):
        for variant in ("B3/E_BOS_UP", "B3/E_FALSE_BREAK"):
            for frame in (Timeframe.H1, Timeframe.D1):
                for strategy in Strategy:
                    inputs, p = model530(variant=variant, frame=frame)
                    proof, safe = proof530(inputs, p, variant, strategy)
                    self.assertIs(proof.state, RangeState385.MATCH)
                    self.assertEqual(proof.private_pivot, D(97))
                    self.assertEqual(proof.private_range.upper, D(110))
                    self.assertEqual(safe["status"], "UNVERIFIED")
                    for value in ("private_range", "private_confirmation", p.event_id, p.event_revision):
                        self.assertNotIn(value, json.dumps(safe))

    def test_first_closed_cross_and_range_boundaries(self):
        for kwargs in (dict(target_close=D(97)), dict(prior_close=D(98)),
                       dict(prior_close=D(89)), dict(target_close=D(111))):
            inputs, p = model530(**kwargs)
            self.assertIs(proof530(inputs, p)[0].state, RangeState385.NONMATCH)

    def test_frozen_range_daily_tail_and_omission(self):
        for close, expected in ((D(89), RangeState385.NONMATCH), (D(100), RangeState385.MATCH)):
            inputs, p = model530(daily_close=close)
            self.assertIs(proof530(inputs, p)[0].state, expected)
            self.assertIs(proof530(inputs, replace(p, d1_stop=p.d1_stop-1))[0].state,
                          RangeState385.BLOCKED)

    def test_explicit_epsilon_and_edges(self):
        for k, state in ((None, RangeState385.DISTANCE), (D(".5"), RangeState385.NONMATCH),
                         (D(".499"), RangeState385.MATCH)):
            inputs, p = model530(epsilon=k)
            self.assertIs(proof530(inputs, p)[0].state, state)

    def test_exact_event_clock_and_expiry(self):
        inputs, p = model530()
        for bad in (replace(p, event_id="wrong"), replace(p, event_revision="wrong"),
                    replace(p, event_known_at_utc=p.event_known_at_utc-timedelta(seconds=1)),
                    replace(p, prior=replace(p.prior, expires_at_utc=p.event_known_at_utc-timedelta(seconds=1)))):
            self.assertIs(proof530(inputs, bad)[0].state, RangeState385.BLOCKED)

    def test_missing_and_prior_block(self):
        inputs, p = model530(missing=True)
        self.assertIs(proof530(inputs, p)[0].state, RangeState385.MISSING)
        inputs, p = model530()
        bad = replace(p, prior=replace(p.prior, candidate_epsilon=None))
        self.assertIs(proof530(inputs, bad)[0].state, RangeState385.BLOCKED)

    def test_invalid_variant_frame_and_witness(self):
        inputs, p = model530()
        self.assertIsNone(run527(inputs, p, variant="B3/E_FALSE_BREAK")[0].private_preview)
        for bad in (replace(p, timeframe=Timeframe.M15), replace(p, target_index=True),
                    replace(p, high_index=3), replace(p, candidate_epsilon=D("-1"))):
            self.assertIsNone(run527(inputs, bad, variant="B3/E_BOS_UP")[0].private_preview)
