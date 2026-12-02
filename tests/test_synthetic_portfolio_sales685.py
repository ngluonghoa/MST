from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_execution659 import T
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales684 import receipt684


class Liquidation685Tests(unittest.TestCase):
    def test_frozen_buy_inventory_and_no_orphan_receipts(self):
        b = partial676()
        s = initial_liquidation685(b)
        self.assertEqual((s.held_shares, s.available_cash, s.total_risk),
                         (100, b.available_cash, b.total_risk))
        for changes in ({"base": None}, {"as_of": T-timedelta(seconds=1)},
                        {"sales": (None,)}, {"receipts": (None,)},
                        {"as_of": receipt684().known_utc, "receipts": (receipt684(),)}):
            with self.assertRaises(ValueError):
                replace(s, **changes)
