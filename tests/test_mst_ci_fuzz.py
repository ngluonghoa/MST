"""Bounded stateful fuzz replay: 8 fixed seeds x 32 operations, no network."""
from dataclasses import replace
from decimal import Decimal
from random import Random
import unittest

from mst_ci_fixture import candle, T, S
from swing_trading.causal import CausalMarketEvent
from swing_trading.market_data import BarClosure, PriceBasis, Quality
from swing_trading.replay import ReplayClock

SEEDS = (61301, 61302, 61303, 61304, 61305, 61306, 61307, 61308)
STEPS = 32


class MSTCIFuzz(unittest.TestCase):
    def test_stateful_replay_against_integer_model(self):
        self.assertEqual(len(set(SEEDS)), 8)
        self.assertEqual(STEPS, 32)
        for seed in SEEDS:
            rng = Random(seed)
            clock = ReplayClock(T)
            model = 0
            bar = candle()
            for step in range(STEPS):
                op = step % 4
                with self.subTest(seed=seed, step=step, operation=op):
                    if op == 0:
                        model += rng.randrange(1, 100)
                        clock.advance_to(T + model*S)
                    elif op == 1:
                        with self.assertRaises(ValueError):
                            clock.advance_to(T + (model-1)*S)
                    elif op == 2:
                        known = model + rng.randrange(-20, 21)
                        self.assertEqual(clock.known(T + known*S), known <= model)
                    else:
                        candidate = replace(bar, quality=rng.choice(tuple(Quality)),
                                            closure=rng.choice(tuple(BarClosure)),
                                            market_bar_key=replace(bar.market_bar_key,
                                                price_basis=rng.choice(tuple(PriceBasis))))
                        expected = (model >= 300 and candidate.quality == Quality.VERIFIED
                                    and candidate.closure == BarClosure.CLOSED
                                    and candidate.market_bar_key.price_basis != PriceBasis.UNKNOWN)
                        self.assertEqual(candidate.eligible_for_confirmed_signals(clock.as_of_utc), expected)
                    self.assertEqual(clock.as_of_utc, T + model*S)

    def test_malformed_candle_corpus(self):
        invalid = (
            {"volume": True}, {"volume": -1}, {"volume": 1.5},
            {"matched_value": Decimal("NaN")}, {"matched_value": Decimal("-1")},
            {"open": Decimal("Infinity")}, {"high": Decimal("NaN")},
            {"observed_minutes": 6}, {"expected_minutes": -1},
            {"bar_end_utc": T}, {"quality": "VERIFIED"}, {"closure": "CLOSED"},
        )
        for seed in SEEDS:
            rng = Random(seed)
            for step in range(STEPS):
                index = step % len(invalid)
                bar = candle(rng.randrange(1, 100000))
                with self.subTest(seed=seed, step=step, case=index):
                    with self.assertRaises((TypeError, ValueError)):
                        replace(bar, **invalid[index])
                    self.assertEqual(bar.volume, 100)
                    with self.assertRaises(ValueError):
                        CausalMarketEvent("E", "R", T + S, T, None)
