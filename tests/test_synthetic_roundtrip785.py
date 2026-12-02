from fractions import Fraction
import unittest
from swing_trading.synthetic_roundtrip779 import drawdown785,equity_rows783
from test_synthetic_roundtrip781 import marks781


class Drawdown785Tests(unittest.TestCase):
    def test_exact_observed_pair_and_peak(self):
        e = marks781()
        rows = equity_rows783(e)
        values = tuple(r.equity for r in rows)
        r = drawdown785(e)
        expected = max((max(values[:i+1])-v)/max(values[:i+1]) for i,v in enumerate(values))
        self.assertEqual(r.maximum,expected)
        self.assertEqual(r.peak,max(values))
        self.assertEqual((values[r.peak_ordinal]-values[r.trough_ordinal])/values[r.peak_ordinal],expected)
        self.assertGreaterEqual(r.maximum,Fraction(0))
