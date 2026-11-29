"""§528 fictional B3 closed false-break/reclaim, separate from BOS_UP."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import json
import unittest

from swing_trading.b3_false_break528 import B3FalseBreakPlan528
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_range527 import config527, run527
from test_causal_indicators import make_bar, snap
from test_engine_range385 import model
from test_s2_rally449 import alter


def model528(tf=Timeframe.M15, *, closes=(D("90.5"), D(88), D(89), D(92)),
             epsilon=D(".25"), missing=False):
    inputs = model()
    start = inputs.snapshots_for(Timeframe.M15)[0].market_bar_key.bar_start_utc
    rows = []
    for i, close in enumerate(closes):
        begin = start+timedelta(minutes=i*(75 if tf is Timeframe.H1 else 20))
        bar = make_bar(5280+i, timeframe=tf, start=begin,
                       open_price=close, high=close+1, low=close-1, close=close)
        if tf is Timeframe.H1:
            end = begin+timedelta(hours=1)
            revision = replace(bar.observation_revision, first_known_time_utc=end,
                               retrieved_at_utc=end+timedelta(minutes=1))
            bar = replace(bar, bar_end_utc=end, observation_revision=revision,
                          retrieved_at_utc=revision.retrieved_at_utc,
                          verified_at_utc=end+timedelta(minutes=2))
        rows.append(snap(bar))
    breach, target = rows[1].selected, rows[-1].selected
    inputs = alter(inputs, tf, tuple(rows[:-1] if missing else rows))
    p = B3FalseBreakPlan528(config527(target_tf=tf), 1, len(rows)-1,
        breach.source_event_ids[0], breach.observation_revision.source_revision_or_payload_digest,
        breach.verified_at_utc, target.verified_at_utc+timedelta(minutes=1), epsilon)
    return inputs, p


def proof528(inputs, p, strategy=Strategy.SHORT):
    row, safe = run527(inputs, p, variant="B3/E_FALSE_BREAK", strategy=strategy)
    return row.private_preview.assessments[-1][1], safe


class B3FalseBreak528Tests(unittest.TestCase):
    def test_both_strategies_and_explicit_frames(self):
        for tf in (Timeframe.M15, Timeframe.H1):
            for strategy in Strategy:
                inputs, p = model528(tf)
                proof, safe = proof528(inputs, p, strategy)
                self.assertIs(proof.state, RangeState385.MATCH)
                self.assertEqual(proof.private_reclaim_distance, D(2))
                self.assertEqual(proof.private_event_id, p.event_id)
                self.assertEqual(safe["status"], "UNVERIFIED")
                for private in ("private_range", "private_event_id", p.event_revision):
                    self.assertNotIn(private, json.dumps(safe))

    def test_closed_breach_first_reclaim_and_boundary(self):
        for closes in ((D("90.5"), D(90), D(89), D(92)),
                       (D("90.5"), D(88), D(91), D(92)),
                       (D("90.5"), D(88), D(89), D(90)),
                       (D("90.5"), D(88), D(89), D(111))):
            inputs, p = model528(closes=closes)
            self.assertIs(proof528(inputs, p)[0].state, RangeState385.NONMATCH)

    def test_explicit_epsilon_and_strict_edge(self):
        for k, state in ((None, RangeState385.DISTANCE), (D(".5"), RangeState385.NONMATCH),
                         (D(".499"), RangeState385.MATCH)):
            inputs, p = model528(epsilon=k)
            self.assertIs(proof528(inputs, p)[0].state, state)

    def test_event_revision_known_clock_expiry(self):
        inputs, p = model528()
        for bad in (replace(p, event_id="wrong"), replace(p, event_revision="wrong"),
                    replace(p, event_known_at_utc=p.event_known_at_utc-timedelta(seconds=1)),
                    replace(p, expires_at_utc=p.expires_at_utc-timedelta(minutes=2))):
            self.assertIs(proof528(inputs, bad)[0].state, RangeState385.BLOCKED)

    def test_missing_or_late_path(self):
        inputs, p = model528(missing=True)
        self.assertIs(proof528(inputs, p)[0].state, RangeState385.MISSING)
        inputs, p = model528()
        rows = inputs.snapshots_for(Timeframe.M15)
        delayed = snap(replace(rows[1].selected, verified_at_utc=rows[2].market_bar_key.bar_start_utc+timedelta(minutes=1)))
        self.assertIs(proof528(alter(inputs, Timeframe.M15, (rows[0], delayed)+rows[2:]), p)[0].state,
                      RangeState385.BLOCKED)

    def test_prior_and_stale_daily_cannot_bypass(self):
        inputs, p = model528()
        self.assertIs(proof528(inputs, replace(p, context=replace(p.context, candidate_k_near=None)))[0].state,
                      RangeState385.BLOCKED)
        daily = inputs.snapshots_for(Timeframe.D1)
        start = inputs.snapshots_for(Timeframe.M15)[0].market_bar_key.bar_start_utc
        # A later daily bar becomes closed before the breach/reclaim and was omitted from the frozen range.
        extra = make_bar(5289, start=start-timedelta(days=1)+timedelta(minutes=5),
                         open_price=D(100), high=D(102), low=D(98), close=D(100))
        self.assertIs(proof528(alter(inputs, Timeframe.D1, daily+(snap(extra),)), p)[0].state,
                      RangeState385.BLOCKED)

    def test_wrong_variant_and_bad_plan(self):
        inputs, p = model528()
        self.assertIsNone(run527(inputs, p, variant="B3/E_BOS_UP")[0].private_preview)
        for bad in (replace(p, breach_index=0), replace(p, reclaim_index=True),
                    replace(p, candidate_epsilon=D("-1")), replace(p, event_id="")):
            self.assertIsNone(run527(inputs, bad, variant="B3/E_FALSE_BREAK")[0].private_preview)
