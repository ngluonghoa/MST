import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from swing_trading.synthetic_constrained_mark949 import cutoffs949, curve954, revisions955


class Revision955Tests(unittest.TestCase):
    def test_reuse_immutable_revision_not_rewrite(self):
        e = cash930()
        times = cutoffs949(e)
        samples = list(samples954(e, tuple(sorted({times[0] + timedelta(seconds=1), *times}))))
        first = samples[0].marks[0]
        samples[1] = replace(samples[1], marks=(first,))
        self.assertIn(first, revisions955(e, tuple(samples), 1))
        samples[1] = replace(samples[1], marks=(replace(first, price=Fraction(11)),))
        with self.assertRaises(ValueError):
            curve954(e, tuple(samples), 1)
