import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import CashEvidence930,sales929
from swing_trading.synthetic_shared_sale909 import Receipt917

def cash930():
    r = replay925(plan919())
    receipts = tuple(sorted((Receipt917((s.fill.order_id,s.fill.observation_id),"cash-fixture",
        s.fill.session_index+2,s.fill.known_utc,s.fill.session_index+2,T+timedelta(days=7),s.proceeds)
        for s in sales929(r)),key=lambda x:x.key))
    return CashEvidence930(r,receipts,T+timedelta(days=8))

class Cash930Tests(unittest.TestCase):
    def test_exact_constrained_receipt_evidence(self):
        c = cash930()
        r = c.receipts[0]
        for receipts in ((r,r),(replace(r,proceeds=r.proceeds+1),),(replace(r,key=("foreign","quote")),)):
            with self.assertRaises(ValueError):
                replace(c,receipts=receipts)
        with self.assertRaises(ValueError):
            replace(c,replay=replay925(replace(plan919(),releases=())))
