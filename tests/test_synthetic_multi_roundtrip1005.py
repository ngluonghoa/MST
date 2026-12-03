import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_roundtrip1004 import samples1004
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_roundtrip999 import boundary1005,curve1004


class MultiBoundary1005Tests(unittest.TestCase):
    def test_boundary_requires_identical_marks_even_if_total_unchanged(self):
        p = multi_cash979()
        b,s = samples1004(p.buys),samples994(p)
        self.assertEqual(boundary1005(p,b,s,0).equity,curve1004(p.buys,b,0)[-1].equity)
        altered = replace(s[0],marks=(replace(s[0].marks[0],price=Fraction(11)),
                                     replace(s[0].marks[1],price=Fraction(9))))
        with self.assertRaises(ValueError):
            boundary1005(p,b,(altered,)+s[1:],0)
