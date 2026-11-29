"""§529 B3 M15 BOS_UP synthetic geometry and exact event regressions."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b3_bos_up529 import B3BosUpPlan529
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_range527 import config527, run527
from test_b3_false_break528 import model528
from test_causal_indicators import make_bar, snap
from test_engine_range385 import model
from test_s2_rally449 import alter


def model529(*, frame=Timeframe.M15, target_close=D(96), prior_close=D(92),
             epsilon=D(".25"), missing=False, prior_low=D(91), delay=1):
    if frame is Timeframe.H1:
        inputs, _ = model528(Timeframe.H1)
        origin_rows = inputs.snapshots_for(Timeframe.H1)[:1]
        inputs = alter(inputs, Timeframe.H1, origin_rows)
        original = ()
    else:
        inputs = model()
        origin_rows = inputs.snapshots_for(Timeframe.M15)
        original = origin_rows
    origin = origin_rows[0].selected
    start = origin.verified_at_utc+timedelta(minutes=delay)
    candles = ((D(92), D(93)), (D(93), D(94)), (D(92), D(93)),
               (prior_close, max(D(93), prior_close)), (target_close, max(D(96), target_close)))
    path = tuple(snap(make_bar(5290+i, timeframe=Timeframe.M15,
                    start=start+timedelta(minutes=20*i), open_price=c,
                    high=h, low=min(c, prior_low), close=c))
                 for i, (c, h) in enumerate(candles))
    target = path[-1].selected
    inputs = alter(inputs, Timeframe.M15, original+(path[:-1] if missing else path))
    p = B3BosUpPlan529(config527(target_tf=frame), len(original), len(original)+4, 1,
        1, 1, TiePolicy.STRICT_V1, target.source_event_ids[0],
        target.observation_revision.source_revision_or_payload_digest,
        target.verified_at_utc, target.verified_at_utc+timedelta(minutes=1), epsilon)
    return inputs, p


def proof529(inputs, p, strategy=Strategy.SHORT):
    row, safe = run527(inputs, p, variant="B3/E_BOS_UP", strategy=strategy)
    return row.private_preview.assessments[-1][1], safe


class B3BosUp529Tests(unittest.TestCase):
    def test_both_strategies_and_context_frames(self):
        for frame in (Timeframe.M15, Timeframe.H1):
            for strategy in Strategy:
                inputs, p = model529(frame=frame)
                proof, safe = proof529(inputs, p, strategy)
                self.assertIs(proof.state, RangeState385.MATCH)
                self.assertEqual(proof.private_micro_high, D(94))
                self.assertEqual(proof.private_event_id, p.event_id)
                self.assertEqual(safe["status"], "UNVERIFIED")
                for private in ("private_range", "private_micro_high", p.event_id, p.event_revision):
                    self.assertNotIn(private, json.dumps(safe))

    def test_no_earlier_cross_wick_or_range_exit(self):
        for kwargs in (dict(target_close=D(94)), dict(prior_close=D(95)),
                       dict(prior_close=D(89)), dict(target_close=D(111))):
            inputs, p = model529(**kwargs)
            self.assertIs(proof529(inputs, p)[0].state, RangeState385.NONMATCH)

    def test_explicit_epsilon_and_strict_edge(self):
        for k, state in ((None, RangeState385.DISTANCE), (D(".5"), RangeState385.NONMATCH),
                         (D(".499"), RangeState385.MATCH)):
            inputs, p = model529(epsilon=k)
            self.assertIs(proof529(inputs, p)[0].state, state)

    def test_event_and_clock(self):
        inputs, p = model529()
        for bad in (replace(p, event_id="wrong"), replace(p, event_revision="wrong"),
                    replace(p, event_known_at_utc=p.event_known_at_utc-timedelta(seconds=1))):
            self.assertIs(proof529(inputs, bad)[0].state, RangeState385.BLOCKED)

    def test_missing_and_no_prior_bypass(self):
        inputs, p = model529(missing=True)
        self.assertIs(proof529(inputs, p)[0].state, RangeState385.MISSING)
        inputs, p = model529()
        self.assertIs(proof529(inputs, replace(p, context=replace(p.context, candidate_k_near=None)))[0].state,
                      RangeState385.BLOCKED)

    def test_omitted_path_and_late_witness(self):
        inputs, p = model529(delay=21)
        rows = inputs.snapshots_for(Timeframe.M15)
        inserted = snap(make_bar(5299, timeframe=Timeframe.M15,
                        start=rows[1].market_bar_key.bar_start_utc-timedelta(minutes=20),
                        open_price=D(92), high=D(93), low=D(91), close=D(92)))
        changed = alter(inputs, Timeframe.M15, rows[:1]+(inserted,)+rows[1:])
        self.assertIs(proof529(changed, replace(p, history_start=p.history_start+1,
                      target_index=p.target_index+1))[0].state, RangeState385.BLOCKED)
        rows = inputs.snapshots_for(Timeframe.M15)
        delayed = snap(replace(rows[2].selected,
                        verified_at_utc=rows[3].market_bar_key.bar_start_utc+timedelta(minutes=1)))
        changed = alter(inputs, Timeframe.M15, rows[:2]+(delayed,)+rows[3:])
        self.assertIs(proof529(changed, p)[0].state, RangeState385.BLOCKED)

    def test_bad_geometry_and_variant(self):
        inputs, p = model529()
        self.assertIsNone(run527(inputs, p, variant="B3/E_FALSE_BREAK")[0].private_preview)
        for bad in (replace(p, target_index=True), replace(p, candidate_epsilon=D("-1")),
                    replace(p, high_index=3), replace(p, event_id="")):
            self.assertIsNone(run527(inputs, bad, variant="B3/E_BOS_UP")[0].private_preview)
