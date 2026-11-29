"""Shrinkable deterministic synthetic properties; no external data."""
from dataclasses import replace
from decimal import Decimal
import unittest

from hypothesis import given, settings, strategies as st

from mst_ci_fixture import candle, T, S
from swing_trading.market_data import BarClosure, PriceBasis, Quality
from swing_trading.replay import ReplayClock

PROFILE = settings(max_examples=128, derandomize=True, database=None, deadline=None)


class MSTCIProperties(unittest.TestCase):
    @PROFILE
    @given(st.integers(1, 1000000), st.integers(1, 10000))
    def test_price_translation(self, value, shift):
        bar = candle(value)
        offset = Decimal(shift)
        moved = replace(bar, open=bar.open + offset, high=bar.high + offset,
                        low=bar.low + offset, close=bar.close + offset)
        self.assertEqual(moved.high - moved.low, bar.high - bar.low)
        self.assertEqual(moved.eligible_for_confirmed_signals(T + 300*S),
                         bar.eligible_for_confirmed_signals(T + 300*S))

    @PROFILE
    @given(st.integers(-500, 500), st.sampled_from(tuple(Quality)),
           st.sampled_from(tuple(BarClosure)), st.sampled_from(tuple(PriceBasis)),
           st.one_of(st.none(), st.integers(0, 100000)),
           st.integers(0, 5))
    def test_independent_eligibility_oracle(self, offset, quality, closure, basis, volume, minutes):
        bar = candle()
        bar = replace(bar, quality=quality, closure=closure, volume=volume,
                      market_bar_key=replace(bar.market_bar_key, price_basis=basis),
                      observed_minutes=minutes)
        expected = (offset >= 0 and quality == Quality.VERIFIED and
                    closure == BarClosure.CLOSED and basis != PriceBasis.UNKNOWN and
                    volume is not None and minutes == 5)
        self.assertEqual(bar.eligible_for_confirmed_signals(T + (300+offset)*S), expected)

    @PROFILE
    @given(st.lists(st.integers(0, 1000), min_size=1, max_size=30),
           st.integers(0, 30000))
    def test_clock_prefix_and_boundary(self, increments, known):
        clock = ReplayClock(T)
        total = 0
        for increment in increments:
            total += increment
            clock.advance_to(T + total*S)
            self.assertEqual(clock.known(T + known*S), known <= total)
            self.assertTrue(clock.known(clock.as_of_utc))

    @PROFILE
    @given(st.integers(1, 100000), st.integers(1, 10000))
    def test_reject_invalid_geometry(self, value, delta):
        bar = candle(value)
        with self.assertRaises(ValueError):
            replace(bar, high=bar.close - Decimal(delta))
        with self.assertRaises(ValueError):
            replace(bar, low=Decimal(-delta))
