from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import Liquidity663
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D


def liquidity663():
    return Liquidity663("obs", "SYNTH", "HOSE", VNAction.BUY, T, T, 1, D("9.5"), 100)


class Liquidity663Tests(unittest.TestCase):
    def test_observation_identity_not_ohlc_fill(self):
        q = liquidity663()
        self.assertEqual(replace(q, available_shares=0).available_shares, 0)
        for changes in ({"observation_id": ""}, {"instrument_id": ""},
                        {"venue": "OTHER"}, {"action": "BUY"}, {"price": D("NaN")},
                        {"known_utc": T-timedelta(seconds=1)}, {"session_index": -1},
                        {"available_shares": -1}, {"available_shares": True}):
            with self.assertRaises(ValueError):
                replace(q, **changes)
