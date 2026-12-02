from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_sales679 import CashReceipt684
from test_synthetic_execution659 import T
from test_synthetic_portfolio_sales683 import cash683


def receipt684():
    return CashReceipt684(cash683(), 2, T+timedelta(days=1), T+timedelta(days=1))


class CashReceipt684Tests(unittest.TestCase):
    def test_cash_receipt_not_before_release(self):
        r = receipt684()
        self.assertEqual(r.proceeds, r.terms.sale.proceeds)
        for changes in ({"terms": None}, {"session_index": 1},
                        {"known_utc": T}, {"event_utc": T-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(r, **changes)
