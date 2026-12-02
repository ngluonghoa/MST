from dataclasses import replace
import unittest
from swing_trading.synthetic_portfolio_sales679 import SaleProof681
from swing_trading.synthetic_execution659 import simulate_settled_sell668
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663
from test_synthetic_portfolio_sales679 import release679


def sale681():
    r = release679()
    o = replace(order660(), action=VNAction.EXIT_LONG_SELL,
                order_id="sale", alert_id="exit")
    v, s = terms661(), session662()
    q = replace(liquidity663(), observation_id="sell-obs", action=VNAction.EXIT_LONG_SELL,
                price=D("10"), available_shares=100)
    inventory, quotes = (r.snapshot(0, T),), (q,)
    f = simulate_settled_sell668(o, v, s, inventory, quotes, T, remaining=200, complete_inventory=True)
    return SaleProof681(o, v, s, inventory, quotes, T, 200, True, f)


class SaleProof681Tests(unittest.TestCase):
    def test_recomputed_settled_sell_proof(self):
        p = sale681()
        self.assertEqual(p.fill.shares, 100)
        for changes in ({"fill": None}, {"fill": replace(p.fill, price=D("11"))},
                        {"complete_inventory": False}, {"quotes": (None,)},
                        {"terms": None}, {"session": None}, {"order": order660()}):
            with self.assertRaises(ValueError):
                replace(p, **changes)
