import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_execution659 import T
from swing_trading.synthetic_multi_cycles1029 import CycleMarks1037
from swing_trading.synthetic_constrained_mark949 import Sample954
from swing_trading.synthetic_benchmark_marks1059 import PairedMarks1059, clocks1060


def pair1060():
    m = Sample954(T,())
    n = Sample954(T+timedelta(seconds=1),())
    a = CycleMarks1037((m,),(m,n),0)
    return PairedMarks1059((a,),(a,))


class PairedClock1060Tests(unittest.TestCase):
    def test_exact_common_clock_and_phase_boundary(self):
        p = pair1060()
        self.assertEqual(clocks1060(p)[0][0],(T,))
        a = p.reference[0]
        for rows in (a.sell[:1],tuple(reversed(a.sell)),a.sell+a.sell):
            with self.assertRaises(ValueError):
                clocks1060(replace(p,reference=(replace(a,sell=rows),)))
