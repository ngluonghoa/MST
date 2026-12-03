from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import Scan860, Schedule860
from test_synthetic_forward859 import plan859
from test_synthetic_temporal809 import day


def schedule860():
    return Schedule860(plan859(), (Scan860("a", "AAA", day(16)), Scan860("b", "BBB", day(17))))


class Schedule860Tests(unittest.TestCase):
    def test_bounded_unique_canonical_schedule(self):
        s = schedule860()
        a, b = s.scans
        for scans in ((), (a, a), (b, a), (a, replace(b, instrument=a.instrument, scheduled_at=a.scheduled_at)),
                      (a, replace(b, scheduled_at=day(20))), [a, b]):
            with self.assertRaises(ValueError):
                replace(s, scans=scans)
        self.assertNotEqual(s.digest, replace(s, scans=(a,)).digest)
