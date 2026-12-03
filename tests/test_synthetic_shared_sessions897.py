from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_sessions889 import replay895,metrics897
from test_synthetic_shared_sessions892 import study892
from test_synthetic_execution659 import D


class Metrics897Tests(unittest.TestCase):
    def test_dated_terms_per_session(self):
        s = study892()
        a,b = s.orders.calendar.pools
        b = replace(b,evidence=replace(b.evidence,terms=replace(b.evidence.terms,revision="fee-v2",buy_fee=D("0.002"))))
        s = replace(s,orders=replace(s.orders,calendar=replace(s.orders.calendar,pools=(a,b))))
        x,y = metrics897(replay895(s))
        self.assertEqual((x.used,y.used,y.unused),(400,200,200))
        self.assertEqual(x.commission,Fraction(19,5))
        self.assertEqual(y.commission,Fraction(19,5))
