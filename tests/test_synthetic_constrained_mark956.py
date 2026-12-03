import unittest
from datetime import timedelta
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark951 import marks_at951
from swing_trading.synthetic_constrained_mark949 import Sample954, cutoffs949, curve954, drawdown956


class Drawdown956Tests(unittest.TestCase):
    def test_observed_peak_trough_and_exact_fraction(self):
        e = cash930()
        times = cutoffs949(e)
        start = times[0]
        dip = start + timedelta(seconds=1)
        points = tuple(sorted({dip, *times}))
        samples = tuple(Sample954(at, marks_at951(e, at,
            Fraction(20 if at == start else 1 if at == dip else 10))) for at in points)
        rows = curve954(e, samples, 0)
        r = drawdown956(e, samples, 0)
        self.assertEqual((r.peak_at, r.trough_at), (start, dip))
        self.assertEqual((r.peak_equity, r.trough_equity), (rows[0].equity, rows[1].equity))
        self.assertEqual(r.maximum, (rows[0].equity - rows[1].equity) / rows[0].equity)
