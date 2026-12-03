import unittest
from datetime import timedelta
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark951 import marks_at951
from swing_trading.synthetic_constrained_mark949 import Sample954, cutoffs949, curve954


def samples954(e, times=None):
    return tuple(Sample954(at, marks_at951(e, at)) for at in
                 (cutoffs949(e) if times is None else times))


class Curve954Tests(unittest.TestCase):
    def test_complete_transition_coverage_and_extra_sample(self):
        e = cash930()
        samples = samples954(e)
        rows = curve954(e, samples, 0)
        self.assertEqual(tuple(r.at for r in rows), cutoffs949(e))
        extra = samples[0].at + timedelta(seconds=1)
        times = tuple(sorted({extra, *cutoffs949(e)}))
        self.assertEqual(len(curve954(e, samples954(e, times), 0)), len(times))
        for bad in ((), samples[:-1], samples[:1] + samples[2:],
                    (samples[0],) + samples, tuple(reversed(samples))):
            with self.assertRaises(ValueError):
                curve954(e, bad, 0)
