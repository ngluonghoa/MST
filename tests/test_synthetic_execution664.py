from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import next_liquidity664
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663


class Selection664Tests(unittest.TestCase):
    def test_earliest_not_future_and_no_tie_guess(self):
        o, v, s, q = order660(), terms661(), session662(), liquidity663()
        later = replace(q, observation_id="later", event_utc=T+timedelta(seconds=1),
                        known_utc=T+timedelta(seconds=1))
        def choose(quotes, complete=True, order=o):
            return next_liquidity664(order, v, s, quotes, T+timedelta(seconds=2),
                                     complete_inventory=complete)
        self.assertEqual(choose((later, q)), q)
        self.assertIsNone(choose((q,), False))
        self.assertIsNone(choose((q, replace(q, observation_id="tie"))))
        for change in ({"instrument_id": "other"}, {"known_utc": T+timedelta(seconds=3)},
                       {"event_utc": T-timedelta(seconds=1)}, {"session_index": 2},
                       {"price": D("10.5")}, {"price": D("9.55")}, {"available_shares": 99}):
            self.assertIsNone(choose((replace(q, **change),)))
        self.assertIsNone(choose((replace(q, action=VNAction.EXIT_LONG_SELL),),
                                 order=replace(o, action=VNAction.EXIT_LONG_SELL)))
        for quotes in ((q, q), (None,)):
            with self.assertRaises(ValueError):
                choose(quotes)
