from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_concurrent_sell769 import ConcurrentReceipts771
from swing_trading.synthetic_portfolio_sales679 import CashReleaseTerms683,CashReceipt684
from test_synthetic_concurrent_sell769 import sell_plan769


def receipts771():
    bought,p = sell_plan769()
    at = p.cutoff+timedelta(days=1)
    records = tuple(s for r in p.results for s in r.records)
    receipts = tuple(CashReceipt684(CashReleaseTerms683(s,"cash-release",s.proof.fill.session_index+1,s.proof.cutoff),
                         s.proof.fill.session_index+1,at,at) for s in records)
    return bought,ConcurrentReceipts771(p,at,receipts)


class Receipts771Tests(unittest.TestCase):
    def test_partial_observed_receipts_no_assumed_cash(self):
        _,r = receipts771()
        self.assertEqual(len(r.receipts),4)
        self.assertEqual(len(replace(r,receipts=r.receipts[:1]).receipts),1)
        self.assertEqual(replace(r,receipts=()).receipts,())
        for changes in ({"plan":None},{"receipts":r.receipts*2},{"receipts":(None,)},
                        {"observed_through":r.plan.cutoff},{"observed_through":r.plan.cutoff-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
