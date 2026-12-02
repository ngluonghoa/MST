from dataclasses import replace
import unittest

from swing_trading.synthetic_execution659 import simulate_fill665
from swing_trading.synthetic_portfolio669 import BuyProof669
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663


def proof669(order=None, terms=None, quotes=None, remaining=None, cutoff=T):
    o = order660() if order is None else order
    v = terms661() if terms is None else terms
    q = (liquidity663(),) if quotes is None else quotes
    n = o.shares if remaining is None else remaining
    s = session662()
    f = simulate_fill665(o, v, s, q, cutoff, remaining=n, complete_inventory=True)
    return BuyProof669(o, v, s, q, cutoff, n, True, f)


class Proof669Tests(unittest.TestCase):
    def test_exact_recomputation_rejects_forged_fill(self):
        p = proof669()
        self.assertEqual(p.fill.shares, 100)
        self.assertFalse(p.fill.externally_verified_fill)
        for changes in ({"fill": replace(p.fill, price=D("8"))},
                        {"fill": replace(p.fill, shares=200)}, {"fill": None},
                        {"complete_inventory": False}, {"terms": None}, {"session": None},
                        {"order": replace(p.order, action=VNAction.EXIT_LONG_SELL)}):
            with self.assertRaises(ValueError):
                replace(p, **changes)
