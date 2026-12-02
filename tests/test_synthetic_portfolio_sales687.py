import unittest
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, apply_sale686, settle_cash687
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682
from test_synthetic_portfolio_sales684 import receipt684


class CashTransition687Tests(unittest.TestCase):
    def test_settlement_no_duplicate_cash(self):
        a = apply_sale686(initial_liquidation685(partial676()), sale682())
        b = settle_cash687(a, receipt684())
        self.assertEqual(b.pending_proceeds, 0)
        self.assertEqual(b.available_cash, a.available_cash+receipt684().proceeds)
        for bad in (None, receipt684()):
            with self.assertRaises(ValueError):
                settle_cash687(b, bad)
