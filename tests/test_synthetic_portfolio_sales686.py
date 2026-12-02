import unittest
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, apply_sale686
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682


class ApplySale686Tests(unittest.TestCase):
    def test_sale_releases_risk_not_unsettled_cash(self):
        s = initial_liquidation685(partial676())
        a = apply_sale686(s, sale682())
        self.assertEqual(a.held_shares, 0)
        self.assertEqual(a.available_cash, s.available_cash)
        self.assertEqual(a.pending_proceeds, sale682().proceeds)
        self.assertEqual(a.total_risk, s.total_risk-sale682().risk_released)
        for bad in (None, sale682()):
            with self.assertRaises(ValueError):
                apply_sale686(a, bad)
