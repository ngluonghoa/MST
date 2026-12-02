from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import SettlementLot668, settled_sell_capacity668, simulate_settled_sell668
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663
from test_synthetic_execution666 import fill666


class Settlement668Tests(unittest.TestCase):
    def test_explicit_released_quantity_no_short_or_oversell(self):
        o = replace(order660(), action=VNAction.EXIT_LONG_SELL)
        f = fill666()
        s = session662()
        lot = SettlementLot668(f, 1, T, 20, T)
        def capacity(lots, order=o, session=s):
            return settled_sell_capacity668(order, session, lots, T)
        self.assertEqual(capacity((lot,)), 80)
        self.assertEqual(capacity((replace(lot, release_session=2, consumed_shares=0),)), 0)
        self.assertEqual(capacity(()), 0)
        self.assertEqual(capacity((lot,), order=replace(o, shares=50)), 50)
        for lots in ((lot,lot), (None,), (replace(lot, release_session=2),),
                     (replace(lot, acquisition=replace(f, instrument_id="other")),),
                     (replace(lot, snapshot_utc=T+timedelta(seconds=1)),)):
            with self.assertRaises(ValueError):
                capacity(lots)
        for order, session in ((order660(), s), (o, replace(s, matching_allowed=False))):
            with self.assertRaises(ValueError):
                capacity((lot,), order, session)
        for changes in ({"acquisition": replace(f, action=VNAction.EXIT_LONG_SELL)},
                        {"acquisition": replace(f, shares=0)}, {"release_session": 0},
                        {"release_known_utc": T+timedelta(seconds=1)},
                        {"consumed_shares": 101}, {"snapshot_utc": T-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(lot, **changes)

    def test_sell_matching_caps_whole_lots_at_snapshot(self):
        o = replace(order660(), action=VNAction.EXIT_LONG_SELL)
        s, v = session662(), terms661()
        lot = SettlementLot668(fill666(), 1, T, 0, T)
        q = replace(liquidity663(), action=VNAction.EXIT_LONG_SELL, price=D("10"), available_shares=300)
        def fill(lots, remaining=200):
            return simulate_settled_sell668(o, v, s, lots, (q,), T,
                                             remaining=remaining, complete_inventory=True)
        self.assertEqual(fill((lot,)).shares, 100)
        self.assertIsNone(fill((replace(lot, consumed_shares=1),)))
        with self.assertRaises(ValueError):
            fill((lot,), 101)
