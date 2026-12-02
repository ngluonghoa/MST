from dataclasses import replace
import unittest
from swing_trading.synthetic_portfolio_metrics699 import MetricScope699, TrackedOrders706
from swing_trading.synthetic_portfolio669 import release_order677
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_portfolio676 import reserved676
from test_synthetic_portfolio_metrics699 import scope699


def inventory706():
    s = scope699()
    return TrackedOrders706(s,(s.state.base.lots[0].proof.order,s.state.sales[0].proof.order),"tracked-r1")


def unfilled706():
    b = reserved676()
    o = b.reservations[0].risk.order
    b = release_order677(b,o.order_id,o.expires_utc)
    s = initial_liquidation685(b)
    return TrackedOrders706(MetricScope699(s,"metric",s.as_of),(o,),"tracked-r1")


class Tracked706Tests(unittest.TestCase):
    def test_exact_tracked_ids_and_zero_fill(self):
        a = inventory706()
        self.assertEqual(len(a.orders),2)
        self.assertEqual(len(unfilled706().orders),1)
        for changes in ({"orders":a.orders[:1]},{"orders":a.orders*2},{"orders":(None,)},
                        {"orders":(replace(a.orders[0],shares=100),a.orders[1])},
                        {"scope":None},{"inventory_revision":""},
                        {"orders":(replace(a.orders[0],order_id="unknown"),a.orders[1])}):
            with self.assertRaises(ValueError):
                replace(a,**changes)
