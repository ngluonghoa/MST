"""Independent narrow oracles for intentional ephemeral mutations."""
from dataclasses import replace
import unittest

from mst_ci_fixture import candle, T, S
from swing_trading.causal import CausalMarketEvent
from swing_trading.market_data import BarClosure, Quality
from swing_trading.replay import ReplayClock


class MSTMutationOracles(unittest.TestCase):
    def test_clock_rejects_backwards(self):
        clock = ReplayClock(T)
        with self.assertRaises(ValueError):
            clock.advance_to(T-S)

    def test_clock_equal_known(self):
        self.assertTrue(ReplayClock(T).known(T))

    def test_event_rejects_lookahead(self):
        with self.assertRaises(ValueError):
            CausalMarketEvent("E", "R", T+S, T, None)

    def test_unverified_never_eligible(self):
        self.assertFalse(replace(candle(), quality=Quality.UNVERIFIED)
                         .eligible_for_confirmed_signals(T+300*S))

    def test_open_never_eligible(self):
        self.assertFalse(replace(candle(), closure=BarClosure.OPEN)
                         .eligible_for_confirmed_signals(T+300*S))

    def test_future_bar_never_eligible(self):
        bar = candle()
        bar = replace(bar, revision=replace(bar.revision, first_known_time_utc=T))
        self.assertFalse(bar.eligible_for_confirmed_signals(T+299*S))

    def test_future_revision_never_eligible(self):
        bar = candle()
        bar = replace(bar, revision=replace(bar.revision, first_known_time_utc=T+301*S))
        self.assertFalse(bar.eligible_for_confirmed_signals(T+300*S))

    def test_bool_volume_rejected(self):
        with self.assertRaises(ValueError):
            replace(candle(), volume=True)

    def test_partial_minutes_rejected(self):
        self.assertFalse(replace(candle(), observed_minutes=4)
                         .eligible_for_confirmed_signals(T+300*S))
