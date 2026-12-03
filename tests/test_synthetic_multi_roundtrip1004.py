import unittest
from datetime import timedelta
from dataclasses import replace
from test_synthetic_multi_budget969 import multi969
from test_synthetic_multi_roundtrip1002 import marks_at1002
from swing_trading.synthetic_multi_budget969 import trace976
from swing_trading.synthetic_constrained_mark949 import Sample954
from swing_trading.synthetic_multi_roundtrip999 import curve1004,cutoffs999


def samples1004(trace):
    return tuple(Sample954(t,marks_at1002(trace,t)) for t in cutoffs999(trace))


class MultiBuyCurve1004Tests(unittest.TestCase):
    def test_complete_clock_and_immutable_revision(self):
        t = trace976(multi969())
        s = samples1004(t)
        self.assertEqual(tuple(p.balance.at for p in curve1004(t,s,0)),cutoffs999(t))
        extra = s[0].at + timedelta(microseconds=1)
        extended = tuple(sorted({extra,*cutoffs999(t)}))
        self.assertEqual(len(curve1004(t,tuple(Sample954(x,marks_at1002(t,x)) for x in extended),0)),len(extended))
        changed = replace(s[1].marks[0],revision=s[0].marks[0].revision)
        for bad in ((),s[1:],s[:-1],tuple(reversed(s)),(s[0],replace(s[1],marks=(changed,)+s[1].marks[1:]))+s[2:]):
            with self.assertRaises(ValueError):
                curve1004(t,bad,0)
