import unittest
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, apply_sale686, liquidation_report688
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682


class Report688Tests(unittest.TestCase):
    def test_deterministic_no_authority_report(self):
        s = initial_liquidation685(partial676())
        a = liquidation_report688(s)
        self.assertIsNone(a.realized_net_r_ratio)
        b = liquidation_report688(apply_sale686(s, sale682()))
        self.assertEqual(b.realized_net_r_ratio, sale682().net_pnl/sale682().risk_released)
        self.assertEqual(b.decision, "NO_TRADE")
        self.assertFalse(b.validated_backtest)
        self.assertNotEqual(a.digest, b.digest)
        self.assertEqual(a, liquidation_report688(s))
        with self.assertRaises(ValueError):
            liquidation_report688(None)
