import unittest
from fractions import Fraction
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark991 import marks_at991
from swing_trading.synthetic_multi_mark989 import value992


class MultiMarkValue992Tests(unittest.TestCase):
    def test_distinct_prices_and_no_value_after_full_sale(self):
        p = multi_cash979()
        at = p.buys.plan.cutoff
        marks = marks_at991(p,at)
        self.assertEqual(value992(p,at,marks,0),Fraction(12000))
        self.assertEqual(value992(p,at,(marks[0],replace(marks[1],price=Fraction(20))),0),Fraction(18000))
        self.assertEqual(value992(p,p.cutoff,(),0),0)
