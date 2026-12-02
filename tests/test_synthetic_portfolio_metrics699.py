from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_metrics699 import MetricScope699
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, apply_sale686
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682


def scope699(sold=True):
    s = initial_liquidation685(partial676())
    if sold:
        s = apply_sale686(s,sale682())
    return MetricScope699(s,"metric-r1",s.as_of)


class Scope699Tests(unittest.TestCase):
    def test_frozen_synthetic_scope(self):
        a,b = scope699(False),scope699()
        self.assertEqual((a.realized_sale_count,a.remaining_shares),(0,100))
        self.assertEqual((b.realized_sale_count,b.remaining_shares),(1,0))
        for changes in ({"state":None},{"revision":""},{"synthetic_only":False},
                        {"cutoff":b.cutoff+timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(b,**changes)
