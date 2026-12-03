from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_budget899 import _step905,initial902,events901
from swing_trading.synthetic_shared_sessions889 import replay895
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_shared_budget899 import budget899
from test_synthetic_execution659 import T


def cancelled905():
    b = budget899()
    at = T+timedelta(hours=5)
    t = Terminal666("order-1",Lifecycle666.CANCELLED,at,at,"fixture")
    return replace(b,replay=replay895(replace(b.replay.study,terminals=(t,))))


class Release905Tests(unittest.TestCase):
    def test_release_partial_preserves_acquisition_and_cost(self):
        b = cancelled905()
        s = initial902(b)
        for e in events901(b):
            s = _step905(b,s,e)
        self.assertEqual(tuple(x.acquired_shares for x in s.balances),(300,100))
        self.assertEqual(s.reserved(b.risks),0)
        self.assertEqual(s.risk(b.risks),Fraction(2114,5))
