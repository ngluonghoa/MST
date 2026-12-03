import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import events931
from test_synthetic_constrained_cash930 import cash930

class Events931Tests(unittest.TestCase):
    def test_same_time_sale_before_receipt(self):
        c = cash930()
        receipts = tuple(replace(r,received_at=r.known_at,received_session=r.release_session)
                         for r in c.receipts)
        rows = events931(replace(c,receipts=receipts))
        self.assertEqual(rows,tuple(sorted(rows,key=lambda e:(e.at,e.kind,e.key))))
        for r in receipts:
            self.assertEqual([e.kind for e in rows if e.key==r.key],[0,1])
