from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import replay885,capacity887
from test_synthetic_shared882 import terminals882
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_execution659 import T
from fractions import Fraction


class Capacity887Tests(unittest.TestCase):
    def test_capacity_and_costs_not_double_counted(self):
        e = terminals882()
        r = capacity887(replay885(e))
        self.assertEqual((r.supplied,r.used,r.unused,r.requested,r.filled,r.outstanding),(400,400,0,400,400,0))
        self.assertEqual(r.gross,3800)
        self.assertEqual(r.commission,Fraction(19,5))
        self.assertEqual(r.slippage,4)
        self.assertEqual(r.cash_delta,-Fraction(19039,5))
        t = Terminal666("order-0",Lifecycle666.CANCELLED,T,T,"fixture")
        r = capacity887(replay885(replace(e,terminals=(t,))))
        self.assertEqual((r.used,r.unused,r.outstanding),(200,200,200))
