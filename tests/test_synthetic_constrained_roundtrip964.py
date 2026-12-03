import unittest
from datetime import timedelta
from test_synthetic_shared_sale909 import buys909
from test_synthetic_constrained_roundtrip962 import buy_marks_at962
from swing_trading.synthetic_constrained_mark949 import Sample954
from swing_trading.synthetic_constrained_roundtrip959 import buy_cutoffs959, buy_curve964


def buy_samples964(trace, times=None):
    return tuple(Sample954(t, buy_marks_at962(trace, t)) for t in
                 (buy_cutoffs959(trace) if times is None else times))


class BuyCurve964Tests(unittest.TestCase):
    def test_required_clock_and_optional_marks(self):
        t = buys909()
        times = buy_cutoffs959(t)
        samples = buy_samples964(t)
        self.assertEqual(tuple(p.balance.at for p in buy_curve964(t, samples, 0)), times)
        extra = times[0] + timedelta(microseconds=1)
        extended = tuple(sorted({extra, *times}))
        self.assertEqual(len(buy_curve964(t, buy_samples964(t, extended), 0)), len(extended))
        for bad in ((), samples[1:], samples[:-1], samples[:1] + samples[2:],
                    (samples[0],) + samples, tuple(reversed(samples))):
            with self.assertRaises(ValueError):
                buy_curve964(t, bad, 0)
