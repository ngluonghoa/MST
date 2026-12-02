from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import concurrent_sell774,sale_capital776
from test_synthetic_concurrent_sell771 import receipts771


class Capital776Tests(unittest.TestCase):
    def test_no_unsettled_cash_credit_and_peak_pending(self):
        _,e = receipts771()
        all_cash = sale_capital776(concurrent_sell774(e))
        no_cash = sale_capital776(concurrent_sell774(replace(e,receipts=())))
        self.assertEqual(all_cash.net_proceeds,no_cash.net_proceeds)
        self.assertEqual(all_cash.pending_new_cash,0)
        self.assertEqual(no_cash.pending_new_cash,no_cash.net_proceeds)
        self.assertEqual(no_cash.final_available_cash,e.plan.initial.available_cash)
        self.assertEqual(all_cash.risk_released,e.plan.initial.total_risk)
        self.assertEqual(all_cash.sold_shares,400)
        self.assertEqual(all_cash.peak_total_pending_cash,all_cash.net_proceeds)
        with self.assertRaises(ValueError):
            sale_capital776(None)
