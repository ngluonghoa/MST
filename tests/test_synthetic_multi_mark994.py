import unittest
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark991 import marks_at991
from swing_trading.synthetic_constrained_mark949 import Sample954
from swing_trading.synthetic_multi_mark989 import cutoffs989,curve994


def samples994(p):
    return tuple(Sample954(t,marks_at991(p,t)) for t in cutoffs989(p))


class MultiMarkCurve994Tests(unittest.TestCase):
    def test_complete_causal_clock(self):
        p = multi_cash979()
        s = samples994(p)
        rows = curve994(p,s,0)
        self.assertEqual(tuple(r.at for r in rows),cutoffs989(p))
        for bad in ((),s[1:],s[:-1],s[:1]+s[2:],tuple(reversed(s))):
            with self.assertRaises(ValueError):
                curve994(p,bad,0)
