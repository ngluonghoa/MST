from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sale909 import Receipt917,Cash917,liquidation915
from test_synthetic_shared_sale911 import sale911
from test_synthetic_execution659 import T


def cash917():
    l = liquidation915(sale911())
    receipts = tuple(sorted((Receipt917((s.fill.order_id,s.fill.observation_id),"cash-fixture",
        s.fill.session_index+2,s.fill.known_utc,s.fill.session_index+2,T+timedelta(days=7),s.proceeds)
        for s in l.sales),key=lambda r:r.key))
    return Cash917(l,receipts,T+timedelta(days=8))


class Cash917Tests(unittest.TestCase):
    def test_exact_receipt_not_imputed(self):
        c = cash917()
        r = c.receipts[0]
        self.assertEqual(len(c.receipts),len(c.liquidation.sales))
        for receipts in ((r,r),(replace(r,proceeds=r.proceeds+1),),
                         (replace(r,received_at=T+timedelta(days=9)),)):
            with self.assertRaises(ValueError):
                replace(c,receipts=receipts)
