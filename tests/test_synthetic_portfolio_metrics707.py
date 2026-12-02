from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_metrics699 import MetricScope699, TrackedOrders706, fill_rates707
from swing_trading.synthetic_portfolio669 import initial_portfolio674
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_portfolio671 import config671
from test_synthetic_portfolio_metrics706 import inventory706, unfilled706


class FillRates707Tests(unittest.TestCase):
    def test_partial_and_no_fill_denominators(self):
        r = fill_rates707(inventory706())
        self.assertEqual((r.tracked_orders,r.any_fill_orders,r.fully_filled_orders,r.partial_orders),(2,2,0,2))
        self.assertEqual((r.any_fill_rate,r.full_fill_rate,r.share_fill_rate),(1,0,Fraction(1,2)))
        z = fill_rates707(unfilled706())
        self.assertEqual((z.zero_fill_orders,z.any_fill_rate,z.share_fill_rate),(1,0,0))
        b = initial_liquidation685(initial_portfolio674(config671()))
        e = fill_rates707(TrackedOrders706(MetricScope699(b,"r",b.as_of),(),"orders"))
        self.assertEqual(e.tracked_orders,0)
        self.assertIsNone(e.any_fill_rate)
        self.assertIsNone(e.full_fill_rate)
        self.assertIsNone(e.share_fill_rate)
        with self.assertRaises(ValueError):
            fill_rates707(None)
