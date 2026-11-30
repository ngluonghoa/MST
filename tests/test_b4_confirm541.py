"""§541 fictional B4 causal confirmation, no action eligibility."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b4_confirm541 import B4ConfirmPlan541
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_early540 import fixture540
from test_b4_transition538 import evaluate
from test_causal_indicators import make_bar, snap
from test_s2_rally449 import alter


def bar541(i, tf, start, close, high, low=D(19)):
    b = make_bar(i, timeframe=tf, start=start, open_price=close, close=close,
                 high=max(high, close), low=min(low, close))
    if tf is Timeframe.H1:
        end = start+timedelta(hours=1)
        revision = replace(b.observation_revision, first_known_time_utc=end,
                           retrieved_at_utc=end+timedelta(minutes=1))
        b = replace(b, bar_end_utc=end, observation_revision=revision,
                    retrieved_at_utc=revision.retrieved_at_utc, verified_at_utc=end+timedelta(minutes=2))
    return snap(b)


def fixture541(tf=Timeframe.H1, frame=Timeframe.H1, *, close=D(27), previous=D(23), missing=False):
    inputs, early = fixture540(tf)
    origin = inputs.snapshots_for(Timeframe.M15)[early.target_index].selected
    rows = inputs.snapshots_for(frame)
    start = origin.verified_at_utc+timedelta(minutes=1)
    cadence = {Timeframe.M15: timedelta(minutes=20), Timeframe.H1: timedelta(minutes=75),
               Timeframe.D1: timedelta(days=1)}[frame]
    shapes = ((D(23), D(24)), (D(24), D(26)), (D(23), D(24)),
              (previous, max(D(24), previous)), (close, max(D(27), close)))
    path = tuple(bar541(54100+i, frame, start+i*cadence, c, h) for i, (c, h) in enumerate(shapes))
    target = path[-1].selected
    d1_stop = len(inputs.snapshots_for(Timeframe.D1)) + (4 if frame is Timeframe.D1 else 0)
    inputs = alter(inputs, frame, rows+(path[:-1] if missing else path))
    return inputs, B4ConfirmPlan541(early, frame, len(rows), len(rows)+4, 1,
        B2PivotPolicy516(1, 1, TiePolicy.STRICT_V1), d1_stop, target.source_event_ids[0],
        target.observation_revision.source_revision_or_payload_digest, target.verified_at_utc)


def rf541(inputs, p, strategy=Strategy.SHORT):
    r, s = evaluate(inputs, p, strategy)
    return r.private_preview.assessments[-1][1], s


class B4Confirm541Tests(unittest.TestCase):
    def test_frames_strategies_and_redaction(self):
        for tf in (Timeframe.H1, Timeframe.D1):
            for frame in (Timeframe.M15, Timeframe.H1, Timeframe.D1):
                for strategy in Strategy:
                    inputs, p = fixture541(tf, frame)
                    proof, safe = rf541(inputs, p, strategy)
                    self.assertIs(proof.state, RangeState385.MATCH, proof.reason)
                    self.assertEqual(proof.private_pivot, D(26))
                    self.assertEqual(safe["status"], "UNVERIFIED")
                    self.assertFalse(safe["phases"][-1]["action_eligible"])
                    self.assertNotIn(p.event_id, json.dumps(safe))

    def test_no_closed_cross_or_floor(self):
        for kw in (dict(close=D(26)), dict(previous=D(27)), dict(previous=D(17))):
            inputs, p = fixture541(**kw)
            self.assertIsNot(rf541(inputs, p)[0].state, RangeState385.MATCH)

    def test_exact_identity_and_clock(self):
        inputs, p = fixture541()
        for bad in (replace(p, event_id="wrong"), replace(p, event_id=p.prior.event_id),
                    replace(p, event_revision="wrong"), replace(p, event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1))):
            self.assertIs(rf541(inputs, bad)[0].state, RangeState385.BLOCKED)

    def test_missing_and_prior(self):
        inputs, p = fixture541(missing=True)
        self.assertIs(rf541(inputs, p)[0].state, RangeState385.MISSING)
        inputs, p = fixture541()
        bad = replace(p, prior=replace(p.prior, candidate_epsilon=None))
        self.assertIs(rf541(inputs, bad)[0].state, RangeState385.BLOCKED)

    def test_witness_and_frame_config(self):
        inputs, p = fixture541()
        for bad in (replace(p, timeframe=Timeframe.M5), replace(p, high_index=3),
                    replace(p, target_index=True), replace(p, prior=None)):
            _, s = evaluate(inputs, bad)
            self.assertTrue(all(v["ingredient_state"] == "CONFIG_REJECTED" for v in s["phases"]))
