import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import report938
from test_synthetic_constrained_cash930 import cash930

class Report938Tests(unittest.TestCase):
    def test_digest_receipt_sensitive_and_no_trade_authority(self):
        c = cash930()
        r = report938(c)
        self.assertEqual(r,report938(c))
        self.assertNotEqual(r.digest,report938(replace(c,receipts=())).digest)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.real_settlement_verified)
