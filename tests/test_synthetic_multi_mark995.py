import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_mark989 import revisions995,curve994


class MultiMarkRevisions995Tests(unittest.TestCase):
    def test_mark_revision_rewrite_rejected_across_book_samples(self):
        p = multi_cash979()
        s = list(samples994(p))
        old = s[0].marks[0]
        i = next(i for i,x in enumerate(s[1:],1) if x.marks)
        changed = replace(s[i].marks[0],revision=old.revision,price=Fraction(15))
        s[i] = replace(s[i],marks=(changed,)+s[i].marks[1:])
        with self.assertRaises(ValueError):
            revisions995(p,tuple(s),0)
        with self.assertRaises(ValueError):
            curve994(p,tuple(s),0)
