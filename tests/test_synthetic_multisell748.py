from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import multi_sell746,settle_all748
from swing_trading.synthetic_portfolio_sales679 import CashReleaseTerms683,CashReceipt684
from test_synthetic_multisell744 import two_sessions744


class Settlement748Tests(unittest.TestCase):
    def test_all_new_sale_receipts_credit_exactly_once(self):
        result = multi_sell746(two_sessions744())
        pending = result.liquidation
        at = pending.as_of+timedelta(days=1)
        receipts = tuple(CashReceipt684(CashReleaseTerms683(s,"cash-release",s.proof.fill.session_index+1,s.proof.cutoff),
                                         s.proof.fill.session_index+1,at+timedelta(seconds=i),at+timedelta(seconds=i))
                         for i,s in enumerate(result.records))
        settled = settle_all748(result,receipts)
        self.assertEqual(settled.pending_proceeds,0)
        self.assertEqual(settled.available_cash-pending.available_cash,pending.pending_proceeds)
        self.assertEqual(settled.total_risk,pending.total_risk)
        self.assertEqual(settled,settle_all748(result,receipts))
        for bad in (receipts[:1],(receipts[0],receipts[0]),receipts[::-1],(None,receipts[1]),list(receipts)):
            with self.assertRaises(ValueError):
                settle_all748(result,bad)
        with self.assertRaises(ValueError):
            settle_all748(None,receipts)
