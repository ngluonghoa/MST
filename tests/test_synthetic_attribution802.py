from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import equity_deltas802
from swing_trading.synthetic_roundtrip779 import equity_rows783
from test_synthetic_roundtrip781 import marks781


class Deltas802Tests(unittest.TestCase):
    def test_observed_delta_conservation_and_telescoping(self):
        e = marks781()
        rows = equity_rows783(e)
        ds = equity_deltas802(e)
        self.assertEqual(len(ds),len(rows)-1)
        for a,b,d in zip(rows,rows[1:],ds):
            self.assertEqual(d.ordinal,b.transition.ordinal)
            self.assertEqual(d.equity,b.equity-a.equity)
            self.assertEqual(d.equity,d.settled_cash+d.receivables+d.marked_holdings)
        self.assertEqual(sum((d.equity for d in ds),Fraction(0)),rows[-1].equity-rows[0].equity)
